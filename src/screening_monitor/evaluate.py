"""Score the detector, two baselines and the Claude agent against the answer key.

python -m screening_monitor.evaluate detector   # 20 held-out datasets, no Claude
python -m screening_monitor.evaluate agent      # the held-out dataset Claude has been run on
python -m screening_monitor.evaluate cdc        # real CDC weekly data: flags only, nothing to score against
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import pandas as pd

from . import DATA, REPORTS, TRUTH
from .detect import Screen, full_scan, naive_scan, to_finding
from .plant import plant_world
from .score import score, wilson
from .simulate import CFG, weekly


def rules_label(f, w, wk):
    """Fixed-rule labeler: what a sensible analyst could script without Claude."""
    o, log = w.orders, w.load_log
    t, p = f["territory"], f["provider"]
    here = o[(o.territory_id == t) & (o.week == wk)] if not p else o[(o.provider_id == p) & o.week.isin([wk - 1, wk])]
    if f["level"] == "territory":
        bad = log[(log.territory_id == t) & (log.week == wk) & (log.status != "OK")]
        if len(bad) or not len(here) or here.day.nunique() < 5:
            return "data_problem"
        if ((here.reported_date - here.order_date).dt.days > 5).mean() > .05:
            return "data_problem"
    if len(here) and here.source_order_no.duplicated().mean() > .05:
        return "data_problem"
    h = w.territory_history
    if len(h) and f["level"] == "territory" and (pd.to_datetime(h.effective_date) >= w.weeks[wk - 1]).any():
        x = h[(pd.to_datetime(h.effective_date) >= w.weeks[wk - 1]) & (pd.to_datetime(h.effective_date) <= w.weeks[wk])]
        if ((x.old_territory_id == t) | (x.new_territory_id == t)).any():
            return "data_problem"
    return "business_signal"


def scan_seed(seed):
    w = plant_world(seed)
    wk = weekly(w.orders)
    ours, naive = {}, {}
    for r in w.review:
        s = Screen(wk[wk.week <= r])
        ours[r] = [to_finding({**f, "label": rules_label(f, w, r)}) for f in full_scan(s, w.orders, r) if f["status"] == "new"]
        naive[r] = [to_finding({**f, "label": rules_label(f, w, r)}) for f in naive_scan(s, r)]
    planted = {t["week"] for t in w.truth}
    out = {}
    for name, fs in (("Detector + fixed rules", ours), ("Simple 30% rule + fixed rules", naive)):
        rows, false = score(fs, w.truth)
        out[name] = (rows, {k: len(v) for k, v in false.items()}, [k for k in false if k not in planted])
    return seed, out


def line(name, rows, false, quiet):
    n, c, ok = len(rows), sum(r["caught"] for r in rows), sum(r["correct"] for r in rows)
    ci = lambda k, m: "{:.0%} ({}/{}, 95% CI {:.0%}-{:.0%})".format(k / m if m else 0, k, m, *wilson(k, m))
    q = [false[k] for k in quiet]
    return {"Method": name, "Caught": ci(c, n), "Label right, of caught": ci(ok, c), "Caught and labeled right": ci(ok, n),
            "False alarms per week": round(sum(false.values()) / len(false), 1),
            "in quiet weeks": round(sum(q) / len(q), 1) if q else None}


def md(df, index=False):
    df = df.reset_index() if index else df
    f = lambda v: "" if v is None or v != v else str(v)
    return "\n".join(["| " + " | ".join(map(str, df.columns)) + " |", "|" + "---|" * len(df.columns)]
                     + ["| " + " | ".join(f(v) for v in r) + " |" for r in df.itertuples(index=False)])


def by(rows, key):
    d = pd.DataFrame(rows)
    g = d.groupby(key).agg(planted=("caught", "size"), caught=("caught", "sum"), labeled_right=("correct", "sum"))
    return g


def detector():
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(scan_seed, CFG["test_seeds"]))
    names, table, parts = list(res[0][1]), [], []
    for n in names:
        rows = [r for _, o in res for r in o[n][0]]
        false = {(s, k): v for s, o in res for k, v in o[n][1].items()}
        table.append(line(n, rows, false, [(s, k) for s, o in res for k in o[n][2]]))
        if n == names[0]:
            d = pd.DataFrame(rows)
            piv = d.pivot_table(index=["label", "kind"], columns="size", values="caught", aggfunc="mean")[["small", "medium", "large"]]
            piv = (piv * 100).round().astype("Int64").astype(str) + "%"
            piv["all"] = (d.groupby(["label", "kind"]).caught.mean() * 100).round().astype(int).astype(str) + "%"
            piv["labeled right (rules), of caught"] = (d[d.caught].groupby(["label", "kind"]).correct.mean() * 100).round().astype(int).astype(str) + "%"
            parts = ["", "## Detector catch rate by type and size", "", md(piv, True)]
    text = [f"# Held-out detector results: {len(res)} simulated datasets, {len(rows)} planted anomalies", "",
            "Simulated data. These are not real-world accuracy figures.", "", md(pd.DataFrame(table)), *parts]
    (REPORTS / "eval_detector.md").write_text("\n".join(text) + "\n", encoding="utf-8")
    print("\n".join(text))


def agent():
    seed = CFG["demo_seed"]
    key = json.loads((TRUTH / f"answer_key_s{seed}.json").read_text())
    idx, truth, fs = key["review_weeks"], key["anomalies"], {}
    for day, wk in idx.items():
        p = REPORTS / f"s{seed}" / day / "findings.json"
        if p.exists():
            fs[wk] = [{**f, "territories": f["territory_ids"], "providers": f["provider_ids"]}
                      for f in json.loads(p.read_text())["findings"]]
    rows, false = score(fs, truth)
    rows = [r for r in rows if r["week"] in fs]
    planted = {t["week"] for t in truth}
    table = [line("Claude agent", rows, {k: len(v) for k, v in false.items()}, [k for k in false if k not in planted])]
    _, base = scan_seed(seed)
    for n, (r, f, q) in base.items():
        table.append(line(n, [x for x in r if x["week"] in fs], {k: v for k, v in f.items() if k in fs}, [k for k in q if k in fs]))
    rules = {r["anomaly_id"]: r for r in base["Detector + fixed rules"][0]}
    back = {v: k for k, v in idx.items()}
    wrong = pd.DataFrame([{"week": back[r["week"]], "planted": r["kind"], "size": r["size"], "truth": r["label"],
                           "Claude": r["given"] if r["caught"] else "not reported",
                           "detector flagged it": "yes" if rules[r["anomaly_id"]]["caught"] else "no"} for r in rows if not r["correct"]])
    fa = pd.DataFrame([{"week": back[k], "finding": f["title"], "label": f["label"], "confidence": f["confidence"]} for k, v in false.items() for f in v])
    trace = pd.DataFrame(rows).assign(trace=lambda d: d.has_trace.map({True: "log/event entry exists", False: "no log/event entry"}))
    both = [r for r in rows if r["caught"] and rules[r["anomaly_id"]]["caught"]]
    c, u = sum(r["correct"] for r in both), sum(rules[r["anomaly_id"]]["correct"] for r in both)
    text = [f"# Claude agent results: {len(fs)} held-out weeks, {len(rows)} planted anomalies", "",
            "One simulated dataset, one run per week. Not a real-world accuracy figure.", "", md(pd.DataFrame(table)), "",
            f"On the {len(both)} anomalies both reported: Claude labeled {c} right, the fixed rules {u}.", "",
            "## By type", "", md(by(rows, ["label", "kind"]), True), "", "## With and without a helpful log or event entry", "",
            md(by(trace.to_dict("records"), "trace"), True), "", "## Missed or mislabeled", "", md(wrong) if len(wrong) else "None.",
            "", "## False alarms", "", md(fa) if len(fa) else "None."]
    (REPORTS / "eval_agent.md").write_text("\n".join(text) + "\n", encoding="utf-8")
    pd.DataFrame(rows).to_csv(REPORTS / "eval_agent_rows.csv", index=False)
    print("\n".join(text))


def cdc():
    """Real weekly RSV PCR test counts for 10 HHS regions; regions stand in for territories."""
    d = pd.read_csv(DATA / "raw" / "cdc_nrevss_rsv.csv")
    d = d[d.testtype == "PCR"].assign(date=lambda x: pd.to_datetime(x.repweekdate, format="%d%b%Y"))
    d["week"] = ((d.date - d.date.min()).dt.days // 7).astype(int)
    wk = pd.DataFrame({"provider_id": "R" + d.hhs_region.astype(str).str.zfill(2), "territory_id": "R" + d.hhs_region.astype(str).str.zfill(2),
                       "test_type": "MAMMO", "week": d.week, "n": d.rsvtest})
    last, rows = int(wk.week.max()), []
    for w in range(last - 51, last + 1):
        s = Screen(wk[wk.week <= w])
        rows += [{"week": (d.date.min() + pd.Timedelta(7 * w, "D")).strftime("%Y-%m-%d"), "HHS region": int(f["territory"][1:]),
                  "tests": f["observed"], "expected": f["expected"], "change %": f["pct"], "pattern": f["pattern"]}
                 for f in s.scan() if f["level"] == "territory" and f["status"] == "new"]
    t = pd.DataFrame(rows)
    text = ["# Detector on real CDC data (NREVSS RSV PCR tests, weekly, by HHS region)", "",
            f"Last 52 weeks in the file, ending {d.date.max():%Y-%m-%d}. {len(t)} flags over 520 region-weeks.",
            "There is no answer key, so this shows that the detector runs on real weekly counts, not that the flags are right.",
            "Respiratory testing is far more seasonal than cancer screening, so more flags are expected here.", "", md(t.head(40))]
    (REPORTS / "real_data_check_cdc.md").write_text("\n".join(text) + "\n", encoding="utf-8")
    print("\n".join(text[:14]))


if __name__ == "__main__":
    {"detector": detector, "agent": agent, "cdc": cdc}[sys.argv[1]]()
