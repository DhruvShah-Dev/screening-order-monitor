"""Match findings to the answer key. Used identically for every method being compared.

caught      : same level, shares the territory/provider, compatible direction, in the review week
              (a gradual decline also counts if reported in an earlier review week after it began).
neutral     : about something planted earlier or an aftermath of it; neither credit nor penalty.
false alarm : anything else.
"""
import math


def overlaps(f, t):
    if f["level"] == "provider":
        return bool(set(f["providers"]) & (set(t["providers"]) | set(t.get("moved", []))))
    return t["level"] == "territory" and bool(set(f["territories"]) & set(t["territories"]))


def matches(f, t):
    return (f["level"] == t["level"] and overlaps(f, t)
            and ("mixed" in (f["direction"], t["direction"]) or f["direction"] == t["direction"]))


def score(findings_by_week, truth):
    """findings_by_week: {week: [finding]}. Returns (one row per planted anomaly, false alarms by week)."""
    rows = {t["anomaly_id"]: {**{k: t[k] for k in ("anomaly_id", "week", "kind", "label", "size", "level", "has_trace")},
                              "caught": False, "given": None} for t in truth}
    false = {}
    for wk, fs in findings_by_week.items():
        false[wk] = []
        for f in fs:
            hit = [t for t in truth if matches(f, t) and
                   (t["week"] == wk or (t["kind"] == "territory_decline" and t["start"] <= wk <= t["week"]))]
            for t in hit:
                r = rows[t["anomaly_id"]]
                r["caught"] = True
                # If several findings hit one anomaly, all must agree to earn the label.
                r["given"] = f["label"] if r["given"] in (None, f["label"]) else "conflicting"
            if not hit and not any(overlaps(f, t) and t["start"] <= wk <= t["end"] + 3 for t in truth):
                false[wk].append(f)
    out = list(rows.values())
    for r in out:
        r["correct"] = r["caught"] and r["given"] == r["label"]
    return out, false


def wilson(k, n, z=1.96):
    if not n:
        return (0.0, 1.0)
    p, d = k / n, 1 + z * z / n
    c, h = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0, c - h), min(1, c + h))
