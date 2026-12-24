"""Turn accepted findings into a one-page draft. Headline totals are computed here, not by Claude."""
import json

from . import REPORTS
from .db import snapshot_path
from .sqltool import query

NAMES = {"business_signal": "Business signal", "data_problem": "Data problem"}
BANNER = "DRAFT for review. Simulated weekly data on real CMS provider profiles; not real clinical activity."


def headline(seed, week):
    _, rows, _ = query(snapshot_path(seed, week),
                       f"SELECT week_start, SUM(orders) FROM weekly_orders WHERE week_start >= date('{week}','-28 day') GROUP BY 1 ORDER BY 1")
    now, before = rows[-1][1], [r[1] for r in rows[:-1]]
    return now, round(sum(before) / len(before))


def write_report(seed, week):
    folder = REPORTS / f"s{seed}" / week
    d = json.loads((folder / "findings.json").read_text())
    now, avg = headline(seed, week)
    L = [f"# Screening orders: week of {week}", "", f"**{BANNER}**", "", d["summary"], "",
         f"Total orders as loaded: **{now:,}** ({(now / avg - 1):+.0%} vs. the previous 4-week average of {avg:,}).", ""]
    if d["findings"]:
        L += ["| Finding | Label | Confidence | Where |", "|---|---|---|---|"]
        for f in d["findings"]:
            L.append(f"| {f['title']} | {NAMES[f['label']]} | {f['confidence']} | {', '.join(f['provider_ids'] or f['territory_ids'])} |")
    else:
        L.append("No findings this week.")
    for f in d["findings"]:
        L += ["", f"## {f['title']}", "", f["what_changed"], "", f"**{NAMES[f['label']]} ({f['confidence']} confidence).** {f['why_this_label']}", ""]
        L += [f"- {e['claim']}" + ("" if e["verified"] else " **(could not be verified)**") for e in f["evidence"]]
        L += ["", f"Other possible explanation: {f['alternative_explanation']}", "", f"Next check: {f['next_check']}"]
    if d["dismissed"]:
        L += ["", "## Looked at and set aside", ""]
        ent = {x["flag_id"]: x["provider"] or x["territory"] for x in d["flags"]}
        L += [f"- {ent.get(x['flag_id'], x['flag_id'])}: {x['reason']}" for x in d["dismissed"]]
    (folder / "report.md").write_text("\n".join(L) + "\n", encoding="utf-8")
