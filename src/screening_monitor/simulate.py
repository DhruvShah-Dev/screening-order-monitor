"""Build a simulated weekly order history on top of real CMS provider volumes.

REAL      : each provider's state, specialty, test type(s) and annual volume.
SIMULATED : every weekly order, event, load record and anomaly.
"""
from dataclasses import dataclass, field

import numpy as np
import pandas as pd
import yaml

from . import DATA, ROOT

CFG = yaml.safe_load((ROOT / "config.yaml").read_text())
TESTS = ["FOBT", "FIT", "MAMMO", "COLO"]
CODE_TO_TEST = {"82270": "FOBT", "82274": "FIT", "77067": "MAMMO", "G0121": "COLO", "G0105": "COLO"}
TERRITORIES = {
    "T01": ("New England & NY", "CT ME MA NH RI VT NY"),
    "T02": ("Mid-Atlantic", "NJ PA DE MD DC VA WV"),
    "T03": ("Southeast", "NC SC GA FL"),
    "T04": ("Mid-South", "KY TN AL MS AR LA"),
    "T05": ("Great Lakes", "OH MI IN IL WI"),
    "T06": ("Central Plains", "MN IA MO ND SD NE KS"),
    "T07": ("Southwest & Mountain", "TX OK NM AZ CO UT NV ID MT WY"),
    "T08": ("Pacific", "CA OR WA AK HI"),
}
ORG_TYPES = {"Clinical Laboratory", "Ambulatory Surgical Center",
             "Independent Diagnostic Testing Facility (IDTF)"}


@dataclass
class World:
    seed: int
    weeks: pd.DatetimeIndex
    review: list                      # indexes of review weeks
    providers: pd.DataFrame
    lam: np.ndarray                   # expected orders [provider, test, week]
    rng: np.random.Generator
    orders: pd.DataFrame = None
    load_log: pd.DataFrame = None
    territory_history: pd.DataFrame = None
    events: list = field(default_factory=list)
    truth: list = field(default_factory=list)


def select_providers(cfg=CFG):
    """Fixed, documented selection: 50 individual clinicians per territory, weekly volume 4-60."""
    d = pd.read_csv(DATA / "raw" / "cms_screening.csv", dtype=str)
    d.columns = ["npi", "state", "specialty", "code", "n"]
    d["n"] = d.n.astype(float)
    d["test"] = d.code.map(CODE_TO_TEST)
    st = {s: t for t, (_, ss) in TERRITORIES.items() for s in ss.split()}
    d["territory_id"] = d.state.map(st)
    d = d[d.territory_id.notna() & ~d.specialty.isin(ORG_TYPES)]
    p = d.pivot_table(index=["npi", "state", "specialty", "territory_id"], columns="test",
                      values="n", aggfunc="sum", fill_value=0).reset_index()
    p[TESTS] = p[TESTS] * cfg["volume_scale"] / 52
    p = p[p[TESTS].sum(axis=1).between(4, 60)]
    p["group"] = np.where(p.FOBT + p.FIT > 0, "stool", np.where(p.MAMMO > 0, "mammo", "colo"))
    k, rng, out = cfg["providers_per_territory"], np.random.default_rng(0), []
    for _, g in p.groupby("territory_id"):
        stool = g[g.group == "stool"]
        take = [stool.sample(min(20, len(stool)), random_state=rng)]
        rest = k - len(take[0])
        take.append(g[g.group == "colo"].sample(rest // 2, random_state=rng))
        take.append(g[g.group == "mammo"].sample(rest - rest // 2, random_state=rng))
        out.append(pd.concat(take))
    p = pd.concat(out).sample(frac=1, random_state=rng).reset_index(drop=True)
    # Pseudonymise: planting a fake anomaly on a named clinician would be a false claim about them.
    p.insert(0, "provider_id", [f"PRV-{i + 1:04d}" for i in range(len(p))])
    return p.drop(columns=["npi", "group"])


def holiday_factor(weeks):
    f = np.ones(len(weeks))
    for i, w in enumerate(weeks):
        days = pd.date_range(w, periods=5)
        for d in days:
            thanks = d.month == 11 and d.weekday() == 3 and 22 <= d.day <= 28
            if thanks:
                f[i] *= 0.62
            elif (d.month, d.day) in {(12, 25), (1, 1)}:
                f[i] *= 0.60
            elif (d.month, d.day) == (7, 4):
                f[i] *= 0.80
            elif d.weekday() == 0 and ((d.month == 9 and d.day <= 7) or (d.month == 5 and d.day >= 25)):
                f[i] *= 0.84
    return f


def make_world(seed, base=None, cfg=CFG):
    rng = np.random.default_rng(seed)
    base = (select_providers(cfg) if base is None else base).copy()
    W, P = cfg["n_weeks"], len(base)
    weeks = pd.date_range(end=cfg["last_week"], periods=W, freq="W-MON")
    # Several providers can share a site, so a shared site alone does not prove a split ID.
    site = np.empty(P, object)
    for t, idx in base.groupby("territory_id").groups.items():
        site[idx] = [f"{t}-S{n:02d}" for n in rng.integers(1, 26, len(idx))]
    base["site_id"] = site
    base["created_date"] = (weeks[0] - pd.to_timedelta(rng.integers(30, 1500, P), "D")).strftime("%Y-%m-%d")

    t = np.arange(W)
    doy = weeks.day_of_year.values
    season = {"FOBT": (.06, 75), "FIT": (.10, 75), "MAMMO": (.09, 290), "COLO": (.07, 320)}
    s = np.stack([1 + a * np.cos(2 * np.pi * (doy - pk) / 365.25) for a, pk in season.values()])
    trend = np.exp(rng.normal(0, .06, P)[:, None] * (t - W / 2) / 52)
    lam = base[TESTS].to_numpy()[:, :, None] * s[None] * trend[:, None, :] * holiday_factor(weeks)
    # Natural wobble: provider-week, territory-week and one-week absences (about two a year).
    lam = lam * rng.gamma(1 / .15**2, .15**2, (P, 1, W))
    terr = base.territory_id.str[1:].astype(int).to_numpy() - 1
    lam *= rng.normal(1, .03, (8, W))[terr][:, None, :]
    lam *= np.where(rng.random((P, 1, W)) < 2 / 52, .05, 1)
    H = cfg["history_weeks"]
    return World(seed, weeks, list(range(H, W, cfg["review_every"])), base, lam, rng)


def draw_orders(w: World):
    """Expected volumes -> individual order rows."""
    n = w.rng.poisson(w.lam)
    p, k, wk = np.nonzero(n)
    rep = n[p, k, wk]
    p, k, wk = np.repeat(p, rep), np.repeat(k, rep), np.repeat(wk, rep)
    N = len(p)
    day = w.rng.choice(5, N, p=[.22, .22, .20, .19, .17])
    reported = w.weeks.values[wk] + day.astype("timedelta64[D]")
    lag = w.rng.choice(4, N, p=[.55, .3, .1, .05])
    o = pd.DataFrame({
        "p": p, "test_type": np.array(TESTS)[k], "week": wk, "day": day,
        "reported_date": reported, "order_date": reported - lag.astype("timedelta64[D]"),
        "territory_id": w.providers.territory_id.to_numpy()[p]})
    numbers = w.rng.permutation(2 * N) + 10_000_000      # sparse, so reissued numbers do not stand out
    o["source_order_no"], w.spare_numbers = numbers[:N], numbers[N:]
    o["batch"] = 1
    w.orders = o


def finish(w: World):
    """File ids, load log and background events; must run after anomalies are planted."""
    rng, o = w.rng, w.orders
    o["provider_id"] = w.providers.provider_id.to_numpy()[o.p]
    o["load_file"] = (o.territory_id + "_" + pd.Series(w.weeks.strftime("%Y%m%d")).to_numpy()[o.week]
                      + "_" + o.batch.astype(str))
    got = o.groupby("load_file").agg(rows=("p", "size"), week=("week", "first"),
                                     territory_id=("territory_id", "first"), batch=("batch", "first"))
    log = got.reset_index()
    log["loaded_at"] = (w.weeks.values[log.week] + np.timedelta64(5, "D")
                        + (log.batch.values - 1) * np.timedelta64(9, "h")
                        + rng.integers(60, 300, len(log)).astype("timedelta64[m]"))
    log["status"], log["message"] = "OK", ""
    # Harmless warnings, so a warning alone is not proof of a data problem.
    noise = rng.random(len(log)) < .04
    log.loc[noise, "status"] = "WARNING"
    log.loc[noise, "message"] = rng.choice(
        ["Trimmed whitespace in header", "Retry succeeded on attempt 2", "3 rows with null fax number"], noise.sum())
    for f, status, msg in getattr(w, "log_overrides", []):
        log.loc[log.load_file == f, ["status", "message"]] = [status, msg]
    extra = getattr(w, "log_extra", [])
    if extra:
        log = pd.concat([log, pd.DataFrame(extra)], ignore_index=True)
    w.load_log = log.drop(columns="batch").sort_values("loaded_at").reset_index(drop=True)
    kinds = ["Regional conference attended", "Territory manager on leave", "New brochure mailed",
             "Lunch-and-learn held", "Payer newsletter mentions screening", "Webinar for office staff"]
    for i in range(20, len(w.weeks)):
        for _ in range(rng.poisson(.7)):
            add_event(w, i, f"T{rng.integers(1, 9):02d}", None, rng.choice(kinds))
    w.providers = w.providers[["provider_id", "territory_id", "state", "specialty", "site_id", "created_date"]]
    return w


def add_event(w, week, territory, provider, text):
    w.events.append({"event_date": (w.weeks[week] + pd.Timedelta(int(w.rng.integers(0, 4)), "D")).strftime("%Y-%m-%d"),
                     "week": week, "territory_id": territory, "provider_id": provider, "description": str(text)})


def weekly(orders):
    """provider x territory x test x week counts, bucketed by reported week."""
    return (orders.groupby(["provider_id", "territory_id", "test_type", "week"], observed=True)
            .size().rename("n").reset_index())
