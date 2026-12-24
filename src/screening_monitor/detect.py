"""Statistical screen for unusual weekly changes. Deterministic; knows nothing about the answer key.

1. Divide out the network-wide week effect (season, holidays) for each test type.
2. Providers: last two weeks vs. trailing baseline, negative-binomial tail probability. Both weeks
   must move the same way, so a single week off is not flagged.
3. Territories: this week's log-ratio vs. its own robust week-to-week spread, plus a slow-drift check.
Known blind spot: a change hitting every territory at once is absorbed by step 1.
"""
import numpy as np
import pandas as pd
from scipy import stats

from .simulate import CFG, TESTS

PHI = 0.015           # extra-Poisson variation of a two-week provider total


def cube(df, key, keys, n_weeks):
    a = np.zeros((len(keys), len(TESTS), n_weeks))
    g = df.groupby([key, "test_type", "week"], observed=True).n.sum().reset_index()
    a[pd.Index(keys).get_indexer(g[key]), pd.Index(TESTS).get_indexer(g.test_type), g.week] = g.n
    return a


def nb_z(y, mu, phi):
    """Signed z-score equivalent of the negative-binomial tail probability."""
    mu = max(mu, .3)
    r = 1 / phi
    p = r / (r + mu)
    if y >= mu:
        return float(-stats.norm.ppf(max(stats.nbinom.sf(y - 1, r, p), 1e-300)))
    return float(stats.norm.ppf(max(stats.nbinom.cdf(y, r, p), 1e-300)))


class Screen:
    def __init__(self, wk, cfg=None):
        self.c = {**CFG["detector"], **(cfg or {})}
        self.W = int(wk.week.max()) + 1
        self.terr = sorted(wk.territory_id.unique())
        self.prov = sorted(wk.provider_id.unique())
        self.T = cube(wk, "territory_id", self.terr, self.W)
        self.P = cube(wk, "provider_id", self.prov, self.W)
        home = wk.sort_values("week").groupby("provider_id").territory_id.last()
        self.home = home.to_dict()
        self.moves = wk[["provider_id", "week", "territory_id"]].drop_duplicates()
        self.N = self._network()

    def _network(self):
        """Expected week effect per test: smooth yearly season x a shared week factor (holidays).

        The week factor is the median over territories of all tests pooled, so a problem in a few
        territories cannot move it much.
        """
        W, t = self.W, np.arange(self.W)
        X = np.c_[np.ones(W), t / 52, np.sin(2 * np.pi * t / 52.18), np.cos(2 * np.pi * t / 52.18)]
        S = np.ones((len(TESTS), W))
        for j in range(len(TESTS)):
            lv = np.maximum(np.median(self.T[:, j], axis=1, keepdims=True), 1)
            y, keep = np.log(np.median(self.T[:, j] / lv, axis=0) + .02), np.ones(W, bool)
            for _ in range(3):                       # drop holiday weeks and other outliers, refit
                beta = np.linalg.lstsq(X[keep], y[keep], rcond=None)[0]
                r = y - X @ beta
                keep = np.abs(r - np.median(r)) < 2.5 * 1.4826 * np.median(np.abs(r - np.median(r))) + 1e-9
            S[j] = np.exp(X @ beta)
        base = np.median(self.T / S[None], axis=2, keepdims=True)
        ratio = self.T.sum(1) / np.maximum((base * S[None]).sum(1), 1)
        return S * np.maximum(np.median(ratio, axis=0), .05)

    def _raw(self, w):
        return self._territories(w) + self._providers(w)

    def _stable(self, w):
        """Territory history rebuilt on the provider list as it stood three weeks ago.

        Without this, an earlier realignment leaves a stale baseline that hides later changes.
        """
        m = self.moves[self.moves.week <= w - 3].sort_values("week").groupby("provider_id").territory_id.last()
        who = m.reindex(self.prov).to_numpy()
        T = self.T.copy()
        for i, t in enumerate(self.terr):
            T[i, :, :w - 2] = self.P[who == t][:, :, :w - 2].sum(0)
        return T

    def _territories(self, w):
        c, out, T = self.c, [], self._stable(w)
        A = T[:, :, :w + 1] / self.N[None, :, :w + 1]
        lo = max(0, w - 2 - c["baseline_weeks"])
        base = np.median(A[:, :, lo:w - 2], axis=2)
        for i, t in enumerate(self.terr):
            series = {k: (T[i, j], base[i, j] * self.N[j]) for j, k in enumerate(TESTS)}
            series["ALL"] = (T[i].sum(0), (base[i][:, None] * self.N).sum(0))
            hits = []
            for k, (y, e) in series.items():
                if e[w] < 10:
                    continue
                r = np.log((y[:w + 1] + .5) / (e[:w + 1] + .5))
                h = r[lo:w - 2]
                sd = max(1.4826 * np.median(np.abs(h - np.median(h))), np.sqrt(1 / e[w] + .02**2))
                z, chg = r[w] / sd, y[w] / e[w] - 1
                rec = dict(level="territory", territory=t, provider=None, test=k, z=round(float(z), 1),
                           observed=int(y[w]), expected=round(float(e[w]), 1), pct=round(100 * float(chg), 1), pattern="step")
                if abs(z) >= c["z_territory"] and abs(chg) >= c["min_territory_change"]:
                    hits.append(rec)
                elif k == "ALL" and w > 40:
                    ref, now = r[w - 34:w - 12], r[w - 2:w + 1]
                    zd = (now.mean() - ref.mean()) / (sd * np.sqrt(1 / 3 + 1 / 22))
                    d = np.exp(now.mean() - ref.mean()) - 1
                    if abs(zd) >= c["z_drift"] and abs(d) >= c["min_drift_change"] and (np.sign(now) == np.sign(zd)).all():
                        hits.append({**rec, "z": round(float(zd), 1), "pct": round(100 * float(d), 1), "pattern": "drift",
                                     "expected": round(float(y[w] / (1 + d)), 1)})
            for sign in (1, -1):        # one incident per territory and direction
                same = [h for h in hits if np.sign(h["z"]) == sign]
                if same and not any(h["test"] == "ALL" for h in same):
                    # Leave out tests where one provider explains most of the change: that is provider news.
                    same = [h for h in same if not self._one_provider(t, h, w)]
                if same:
                    top = next((h for h in same if h["test"] == "ALL"), max(same, key=lambda h: abs(h["z"])))
                    out.append({**top, "also": sorted(h["test"] for h in same if h is not top)})
        return out

    def _one_provider(self, t, hit, w):
        j, i = TESTS.index(hit["test"]), [n for n, p in enumerate(self.prov) if self.home[p] == t]
        X = self.P[i, j, :] / self.N[j]
        dev = (X[:, w] - np.median(X[:, max(0, w - 28):w - 2], axis=1)) * self.N[j, w]
        return np.max(dev * np.sign(hit["z"])) > .5 * abs(hit["observed"] - hit["expected"])

    def _providers(self, w):
        c, out = self.c, []
        A = self.P[:, :, :w + 1] / self.N[None, :, :w + 1]
        lo = max(0, w - 1 - c["baseline_weeks"])
        n2 = self.N[:, w - 1:w + 1]
        for i, p in enumerate(self.prov):
            tot = self.P[i, :, :w + 1].sum(0)
            y2 = tot[w - 1:w + 1]
            rec = dict(level="provider", territory=self.home[p], provider=p, test="ALL")
            if tot[lo:w - 1].sum() == 0:
                if y2.mean() >= c["min_new_provider_weekly"] and y2.min() > 0:
                    out.append({**rec, "z": 9.9, "observed": int(y2.sum()), "expected": 0.0, "pct": None, "pattern": "new", "also": []})
                continue
            H = A[i, :, lo:w - 1]
            s = H.sum(0)
            H = H[:, s > .2 * np.median(s)] if np.median(s) > 0 else H   # ignore weeks off
            b = H.mean(1)
            e = (b[:, None] * n2)
            ew = e.sum(0)
            z = nb_z(y2.sum(), ew.sum(), PHI)
            both = (y2 > 1.25 * ew).all() or (y2 < .75 * ew).all()
            if abs(z) >= c["z_provider"] and both:
                out.append({**rec, "z": round(z, 1), "observed": int(y2.sum()), "expected": round(float(ew.sum()), 1),
                            "pct": round(100 * float(y2.sum() / ew.sum() - 1), 1), "pattern": "step", "also": []})
            elif b[0] + b[1] > 2:                                        # FOBT <-> FIT switch
                y = self.P[i, :2, w - 1:w + 1].sum(1)
                z0, z1 = nb_z(y[0], e[0].sum(), PHI), nb_z(y[1], e[1].sum(), PHI)
                if z0 * z1 < 0 and min(abs(z0), abs(z1)) > 2 and (abs(z0) + abs(z1)) / np.sqrt(2) >= c["z_provider"]:
                    k = int(abs(z1) > abs(z0))
                    out.append({**rec, "test": "FOBT/FIT", "z": round((abs(z0) + abs(z1)) / np.sqrt(2), 1),
                                "observed": int(y[k]), "expected": round(float(e[k].sum()), 1), "pct": None, "pattern": "mix",
                                "also": [f"FOBT {e[0].sum():.0f}->{int(y[0])}", f"FIT {e[1].sum():.0f}->{int(y[1])}"]})
        return out

    def scan(self, w=None):
        """Flags for week w. `status` is 'ongoing' when the same flag was already up a review cycle ago."""
        w = self.W - 1 if w is None else w
        sig = lambda f: (f["level"], f["provider"] or f["territory"], f["test"],
                         f["pattern"] == "mix" or f["z"] > 0)
        before = {sig(f): abs(f["pct"] or 0) for f in self._raw(w - CFG["review_every"])}
        flags = self._raw(w)
        for n, f in enumerate(sorted(flags, key=lambda f: (f["level"] != "territory", -abs(f["z"]))), 1):
            f["flag_id"] = f"F{n:02d}"
            f["direction"] = "mixed" if f["pattern"] == "mix" else "up" if f["z"] > 0 else "down"
            f["window"] = "this week" if f["level"] == "territory" else "last 2 weeks"
            # A flag that got much bigger is treated as new again.
            f["status"] = "ongoing" if sig(f) in before and abs(f["pct"] or 0) < 1.5 * before[sig(f)] + 10 else "new"
        return sorted(flags, key=lambda f: f["flag_id"])


def quality_checks(orders, w):
    """Two routine integrity checks on this week's rows (columns as in the orders table)."""
    now, out = orders[orders.week == w], []
    base = dict(test="ALL", status="new", also=[], window="this week")
    dup = now[now.source_order_no.duplicated(keep=False)]
    for t, g in dup.groupby("territory_id"):
        extra, by = int(g.source_order_no.duplicated().sum()), g.provider_id.value_counts()
        one = len(by) <= 2
        out.append({**base, "level": "provider" if one else "territory", "territory": t,
                    "provider": by.index[0] if one else None, "direction": "up", "pattern": "repeated_source_numbers",
                    "observed": extra, "expected": 0, "z": None, "pct": None})
    days = pd.to_datetime(now.reported_date).dt.day_of_week
    per = pd.crosstab(now.territory_id, days).reindex(columns=range(5), fill_value=0)
    for t, r in per.iterrows():
        gone = [d for d in range(5) if r[d] == 0 and (per[d] > 0).sum() >= 4]   # others did report that day
        if gone and r.sum() > 50:
            out.append({**base, "level": "territory", "territory": t, "provider": None, "direction": "down",
                        "pattern": "empty_weekdays", "observed": 0, "expected": None, "z": None, "pct": None,
                        "also": [["Mon", "Tue", "Wed", "Thu", "Fri"][d] for d in gone]})
    return out


def full_scan(screen, orders, w):
    """Statistical flags plus integrity checks; a check on an already-flagged entity is attached to it."""
    flags = screen.scan(w)
    for q in quality_checks(orders, w):
        who = lambda f: (f["level"], f["provider"] or f["territory"], f["direction"])
        same = next((f for f in flags if who(f) == who(q)), None)
        note = q["pattern"] + (f": {', '.join(q['also'])}" if q["also"] else f": {q['observed']} rows")
        if same:
            same["check"], same["status"] = note, "new"
        else:
            flags.append({**q, "check": note, "flag_id": f"F{len(flags) + 1:02d}"})
    return flags


def naive_scan(s: Screen, w):
    """Baseline for comparison: +/-30% vs the last 4 weeks, series averaging 5+ a week."""
    out = []
    for level, keys, X in (("territory", s.terr, s.T.sum(1)), ("provider", s.prov, s.P.sum(1))):
        m = X[:, w - 4:w].mean(1)
        for i in np.flatnonzero((m >= 5) & (np.abs(X[:, w] / np.maximum(m, .1) - 1) > .3)):
            up = X[i, w] > m[i]
            out.append(dict(level=level, territory=keys[i] if level == "territory" else s.home[keys[i]],
                            provider=None if level == "territory" else keys[i], direction="up" if up else "down", status="new"))
    return out


def to_finding(f):
    return {"level": f["level"], "territories": [f["territory"]], "providers": [f["provider"]] if f["provider"] else [],
            "direction": f["direction"], "label": f.get("label")}
