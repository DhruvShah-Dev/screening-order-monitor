"""Local tool server the agent talks to. Its only data is one database snapshot."""
import json
import os
from pathlib import Path
from typing import Literal

from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations
from pydantic import BaseModel, Field

from .db import NOTES
from .detect import Screen, full_scan
from .sqltool import load_weekly, query, reads_data

DB, OUT = Path(os.environ["SM_DB"]), Path(os.environ["SM_OUT"])
server = MCPServer("screening")
MAX_CHARS = 50_000
_flags = None
_tries = 0
_saved = False
READ = ToolAnnotations(read_only_hint=True, destructive_hint=False, idempotent_hint=True, open_world_hint=False)
SUBMIT = ToolAnnotations(read_only_hint=False, destructive_hint=False, idempotent_hint=False, open_world_hint=False)
REFUSED = "REFUSED. A review is already saved and was not changed; you are done."


def flags():
    global _flags
    if _flags is None:
        wk, rows, weeks = load_weekly(DB)
        _flags = (weeks[-1], full_scan(Screen(wk), rows, len(weeks) - 1))
    return _flags


class Evidence(BaseModel):
    claim: str = Field(description="One sentence containing the number")
    sql: str = Field(description="A SELECT whose result contains that number")
    value: float = Field(description="The number, exactly as the query returns it")


class Finding(BaseModel):
    title: str
    level: Literal["territory", "provider"]
    territory_ids: list[str]
    provider_ids: list[str] = Field(description="Only for provider-level findings; otherwise empty")
    test_types: list[str]
    direction: Literal["up", "down", "mixed"]
    label: Literal["business_signal", "data_problem"]
    confidence: Literal["high", "medium", "low"]
    flag_ids: list[str] = Field(description="Scan flags this explains; empty if you found it yourself")
    what_changed: str
    why_this_label: str
    evidence: list[Evidence]
    alternative_explanation: str
    next_check: str


class Dismissed(BaseModel):
    flag_id: str
    reason: str


@server.tool(annotations=READ)
def get_schema() -> str:
    """Tables, columns and what they mean."""
    _, rows, _ = query(DB, "SELECT sql FROM sqlite_master WHERE type IN ('table','view') AND name NOT LIKE 'sqlite_%'")
    return "\n".join(r[0] for r in rows) + "\n\n" + NOTES


@server.tool(annotations=READ)
def scan_week() -> str:
    """Statistical and integrity flags for the review week. 'ongoing' flags were already up three weeks ago."""
    week, fs = flags()
    return json.dumps({"review_week": week, "flags": fs}, default=str)


@server.tool(annotations=READ)
def run_sql(sql: str) -> str:
    """Run one read-only SELECT (SQLite). At most 200 rows are returned."""
    try:
        cols, rows, more = query(DB, sql)
        body = "\n".join("|".join("" if v is None else str(v) for v in r) for r in rows)
        text = "|".join(cols) + "\n" + body + ("\n(more rows not shown)" if more else "")
        return text if len(text) <= MAX_CHARS else text[:MAX_CHARS] + "\n(output cut; select fewer columns or rows)"
    except Exception as e:
        return f"ERROR: {e}"


def check(e: Evidence):
    seen = []
    try:
        _, rows, _ = query(DB, e.sql, seen=seen)
    except Exception as err:
        return f"query failed: {err}"
    if not reads_data(DB, seen):
        return "query reads no data from a table or view"
    nums = [float(v) for r in rows for v in r if isinstance(v, (int, float))]
    return None if any(abs(v - e.value) <= max(.051, .001 * abs(v)) for v in nums) else "value not in query result"


@server.tool(annotations=SUBMIT)
def submit_findings(findings: list[Finding], dismissed: list[Dismissed], summary: str) -> str:
    """Submit the finished review. Every 'new' flag must be in a finding or dismissed with a reason.
    All evidence queries are re-run; mismatches are sent back to fix."""
    global _tries, _saved
    if _saved or OUT.exists():
        return REFUSED
    _tries += 1
    week, fs = flags()
    done = {i for f in findings for i in f.flag_ids} | {d.flag_id for d in dismissed}
    problems = [f"flag {f['flag_id']} not handled" for f in fs if f["status"] == "new" and f["flag_id"] not in done]
    problems += [f"flag {i} is not in the scan" for i in sorted(done - {f["flag_id"] for f in fs})]
    problems += [f"flag {d.flag_id} dismissed without a reason" for d in dismissed if not d.reason.strip()]
    result = []
    for f in findings:
        d = f.model_dump()
        for e, raw in zip(f.evidence, d["evidence"]):
            err = check(e)
            raw["verified"] = err is None
            if err:
                problems.append(f"'{f.title}': {err} for claim '{e.claim}'")
        if not f.evidence:
            problems.append(f"'{f.title}': no evidence")
        if f.level == "provider" and not f.provider_ids:
            problems.append(f"'{f.title}': provider-level finding needs provider_ids")
        result.append(d)
    if problems and _tries < 4:
        return "NOT ACCEPTED. Fix and resubmit everything:\n- " + "\n- ".join(problems)
    text = json.dumps({"review_week": week, "summary": summary, "findings": result, "flags": fs,
                       "dismissed": [d.model_dump() for d in dismissed], "open_problems": problems}, indent=1, default=str)
    try:
        with OUT.open("x") as out:          # "x" never overwrites, even if the file appeared since the check above
            out.write(text)
    except FileExistsError:
        return REFUSED
    _saved = True
    return "ACCEPTED. The draft is saved for human review; you are done."


if __name__ == "__main__":
    server.run("stdio")
