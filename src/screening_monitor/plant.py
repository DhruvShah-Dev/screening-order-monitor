"""Plant known anomalies. The answer key is returned separately and never stored in the database.

Provider-level changes and remaps start the week BEFORE the review week, because a single
low week is usually just time off. File-level problems hit the review week itself.
"""
import numpy as np
import pandas as pd

from .simulate import CFG, TESTS, add_event, draw_orders, finish, make_world

BUSINESS = ["provider_stop", "provider_surge", "campaign_surge", "territory_drop",
            "territory_decline", "mix_shift", "new_provider"]
DATA = ["missing_feed", "partial_feed", "duplicate_territory", "duplicate_provider",
        "late_orders", "territory_remap", "provider_split"]
LABEL = {**dict.fromkeys(BUSINESS, "business_signal"), **dict.fromkeys(DATA, "data_problem")}
PROVIDER_LEVEL = {"provider_stop", "provider_surge", "mix_shift", "new_provider",
                  "duplicate_provider", "provider_split"}
SIZES = ["small", "medium", "large"]


def schedule(w, cfg):
    """Which anomaly goes in which week: a fixed number of territory-level ones, the rest provider-level."""
    rng, nt = w.rng, cfg["territory_anomalies_per_week"]
    quiet = set(rng.choice(w.review, cfg["quiet_weeks"], replace=False).tolist())
    active = [i for i in w.review if i not in quiet]

    def deal(kinds, n):
        pool = []
        while len(pool) < n:
            pool += rng.permutation(kinds).tolist()
        return pool[:n]
    terr = deal([k for k in BUSINESS + DATA if k not in PROVIDER_LEVEL], nt * len(active))
    prov = deal(sorted(PROVIDER_LEVEL), (cfg["anomalies_per_week"] - nt) * len(active))
    plan = [(active[i % len(active)], k) for i, k in enumerate(terr)]
    plan += [(active[i % len(active)], k) for i, k in enumerate(prov)]
    return sorted(plan, key=lambda x: x[0])


def plant_world(seed, base=None, cfg=CFG):
    w = make_world(seed, base, cfg)
    rng = w.rng
    plan = schedule(w, cfg)
    used, todo, busy, last = set(), [], {}, {}
    w.log_overrides, w.log_extra, hist = [], [], []

    def pick_territory(wk, territory_level):
        """No two anomalies share a territory in a week; territory-level ones rotate to the longest-rested."""
        free = [f"T{t:02d}" for t in rng.permutation(8) + 1 if f"T{t:02d}" not in busy.get(wk, ())]
        if territory_level:
            free = sorted(free, key=lambda t: last.get(t, -99))[:2]
        t = str(rng.choice(free))
        busy.setdefault(wk, set()).add(t)
        if territory_level:
            last[t] = wk
        return t

    def pick_provider(t, lo=8, tests=None):
        p = w.providers
        m = (p.territory_id == t) & (p[TESTS].sum(axis=1) >= lo) & ~p.index.isin(used)
        if tests:
            m &= p[tests].sum(axis=1) >= lo
        if not m.any():
            m = (p.territory_id == t) & ~p.index.isin(used) & (p[tests or TESTS].sum(axis=1) > 0)
        i = int(rng.choice(p.index[m]))
        used.add(i)
        return i

    def add_provider(t, site, like, wk):
        new = w.providers.loc[like].copy()
        new["provider_id"] = f"PRV-{len(w.providers) + 1:04d}"
        new["site_id"], new["created_date"] = site, (w.weeks[wk] - pd.Timedelta(3, "D")).strftime("%Y-%m-%d")
        new[TESTS] = 0.0
        w.providers.loc[len(w.providers)] = new
        w.lam = np.concatenate([w.lam, np.zeros((1, *w.lam.shape[1:]))])
        return len(w.providers) - 1

    for wk, kind in plan:
        t = pick_territory(wk, kind not in PROVIDER_LEVEL)
        size = str(rng.choice(SIZES))
        s = SIZES.index(size)
        rec = {"anomaly_id": f"A{len(w.truth) + 1:02d}", "week": wk, "kind": kind, "label": LABEL[kind],
               "size": size, "level": "provider" if kind in PROVIDER_LEVEL else "territory",
               "territories": [t], "providers": [], "tests": [], "direction": "up",
               "start": wk, "end": wk, "has_trace": False}
        trace = bool(rng.random() < .5)     # half leave a helpful event or log entry
        in_t = np.flatnonzero(w.providers.territory_id == t)

        if kind in PROVIDER_LEVEL:
            rec["start"] = wk - 1
        if kind == "provider_stop":
            i = pick_provider(t, [6, 12, 20][s]); w.lam[i, :, wk - 1:] = 0
            rec.update(providers=[i], direction="down", end=len(w.weeks))
            note = "Provider reported retired / practice closed"
        elif kind == "provider_surge":
            i = pick_provider(t); w.lam[i, :, wk - 1:wk + 4] *= [1.8, 2.4, 3.2][s]
            rec.update(providers=[i], end=wk + 3); note = "Practice launched a screening outreach drive"
        elif kind == "campaign_surge":
            k = int(rng.choice([0, 1, 2, 3], p=[.1, .3, .3, .3]))
            w.lam[in_t, k, wk:wk + 3] *= [1.3, 1.5, 1.8][s]
            rec.update(tests=[TESTS[k]], end=wk + 2); note = f"Awareness campaign live ({TESTS[k]})"
        elif kind == "territory_drop":
            w.lam[in_t, :, wk:wk + 6] *= [.82, .72, .60][s]
            rec.update(direction="down", end=wk + 5); note = "Large regional payer moved to a competing lab"
        elif kind == "territory_decline":
            f = np.ones(len(w.weeks)); f[wk - 9:wk + 1] = np.linspace(1, [.82, .74, .66][s], 10); f[wk + 1:] = f[wk]
            w.lam[in_t] *= f
            rec.update(direction="down", start=wk - 9, end=len(w.weeks)); note = "Sales territory vacant since last quarter"
        elif kind == "mix_shift":
            i = pick_provider(t, 6, ["FOBT", "FIT"])
            a, b = (0, 1) if w.providers.loc[i, "FOBT"] >= w.providers.loc[i, "FIT"] else (1, 0)
            move = [.6, .8, 1.0][s]; moved = w.lam[i, a, wk - 1:] * move
            w.lam[i, b, wk - 1:] += moved; w.lam[i, a, wk - 1:] -= moved
            rec.update(providers=[i], tests=[TESTS[a], TESTS[b]], direction="mixed", end=len(w.weeks))
            note = f"Practice switched stool test protocol to {TESTS[b]}"
        elif kind == "new_provider":
            like = pick_provider(t, [10, 16, 24][s]); used.discard(like)
            i = add_provider(t, f"{t}-S{rng.integers(26, 60)}", like, wk - 1)
            w.lam[i, :, wk - 1:] = w.providers.loc[like, TESTS].to_numpy(float)[:, None]
            rec.update(providers=[i], end=len(w.weeks)); note = "New practice onboarded"
        elif kind == "provider_split":
            old = pick_provider(t, 12)
            i = add_provider(t, w.providers.loc[old, "site_id"], old, wk - 1)
            move = [.6, .8, 1.0][s]
            w.lam[i, :, wk - 1:] = w.lam[old, :, wk - 1:] * move; w.lam[old, :, wk - 1:] *= 1 - move
            rec.update(providers=[old, i], direction="mixed", end=len(w.weeks)); trace, note = False, None
        elif kind == "duplicate_provider":
            i = pick_provider(t); rec.update(providers=[i], end=wk); note = None
        elif kind == "territory_remap":
            other = pick_territory(wk, True)
            rec.update(territories=[t, other], direction="mixed", start=wk - 1, end=len(w.weeks)); note = None
        else:
            note = None
            rec["direction"] = "down" if kind in ("missing_feed", "partial_feed") else "up"
            if kind == "late_orders":
                rec["start"] = wk - 2
        if kind in BUSINESS:
            rec["has_trace"] = trace
            if trace:
                add_event(w, rec["start"] if kind != "territory_decline" else wk - 3, t,
                          w.providers.provider_id[rec["providers"][0]] if rec["providers"] else None, note)
        else:
            rec["has_trace"] = trace
            if rng.random() < .3:           # a plausible but irrelevant event next to a data problem
                add_event(w, wk, t, None, rng.choice(["Awareness campaign planning call",
                                                      "Competitor seen at local clinic", "New rep started in territory"]))
        w.truth.append(rec)
        todo.append((rec, s, trace))

    draw_orders(w)

    # Data problems act on the order rows, after true demand is drawn.
    ds = w.weeks.strftime("%Y%m%d")
    for rec, s, trace in todo:
        o, wk, t, kind = w.orders, rec["week"], rec["territories"][0], rec["kind"]
        here = (o.territory_id == t) & (o.week == wk)
        f = f"{t}_{ds[wk]}_1"
        if kind == "missing_feed":
            w.orders = o[~here]
            if trace:
                w.log_extra.append({"load_file": f, "rows": 0, "week": wk, "territory_id": t, "batch": 1,
                                    "loaded_at": w.weeks[wk] + pd.Timedelta(5, "D"), "status": "FAILED",
                                    "message": "File not received"})
        elif kind == "partial_feed":
            w.orders = o[~(here & (o.day >= [4, 3, 2][s]))]   # last 1, 2 or 3 weekdays never arrive
            if trace:
                w.log_overrides.append((f, "WARNING", "File smaller than expected"))
        elif kind in ("duplicate_territory", "duplicate_provider"):
            if kind == "duplicate_provider":
                here = (o.p == rec["providers"][0]) & o.week.isin([wk - 1, wk])
                dup = o[here].copy()
            else:
                dup = o[here & (rng.random(len(o)) < [.3, .6, 1.0][s])].copy()
            dup["batch"] = 2
            if not trace:                  # harder: the resent rows carry fresh source numbers
                dup["source_order_no"], w.spare_numbers = w.spare_numbers[:len(dup)], w.spare_numbers[len(dup):]
            w.orders = pd.concat([o, dup], ignore_index=True)
        elif kind == "late_orders":
            m = (o.territory_id == t) & o.week.isin([wk - 2, wk - 1]) & (rng.random(len(o)) < [.25, .4, .6][s])
            day = rng.integers(0, 5, m.sum())
            o.loc[m, "week"], o.loc[m, "day"] = wk, day
            o.loc[m, "reported_date"] = w.weeks[wk] + pd.to_timedelta(day, "D")
            if trace:
                w.log_overrides.append((f, "WARNING", "Contains backlog from earlier periods"))
        elif kind == "territory_remap":
            other = rec["territories"][1]
            idx = np.flatnonzero((w.providers.territory_id == t) & ~w.providers.index.isin(used))
            move = rng.choice(idx, [9, 13, 18][s], replace=False)
            rec["moved"] = [w.providers.provider_id[i] for i in move]
            o.loc[o.p.isin(move) & (o.week >= wk - 1), "territory_id"] = other
            if trace:
                hist += [{"provider_id": w.providers.provider_id[i], "old_territory_id": t, "new_territory_id": other,
                          "effective_date": ds[wk - 1][:4] + "-" + ds[wk - 1][4:6] + "-" + ds[wk - 1][6:]} for i in move]
    for rec in w.truth:
        rec["providers"] = [w.providers.provider_id[i] for i in rec["providers"]]
    w.territory_history = pd.DataFrame(hist, columns=["provider_id", "old_territory_id", "new_territory_id", "effective_date"])
    return finish(w)
