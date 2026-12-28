"""The tool server, on a tiny temporary database: no downloads, no network, a stubbed detector."""
import asyncio
import importlib
import json
import sqlite3
import sys

import pytest
from mcp import Client

from screening_monitor.db import SCHEMA, VIEW

WEEK = "2026-01-12"
FLAGS = [{"flag_id": "F01", "status": "new", "territory": "T1", "provider": None},
         {"flag_id": "F02", "status": "ongoing", "territory": "T2", "provider": None}]


@pytest.fixture()
def start(tmp_path, monkeypatch):
    """Import a fresh server: the module reads SM_DB and SM_OUT at import and keeps global state."""
    db, out = tmp_path / "t.db", tmp_path / "findings.json"
    con = sqlite3.connect(db)
    con.executescript(SCHEMA + VIEW)
    con.executemany("INSERT INTO orders(source_order_no, provider_id, territory_id, test_type, reported_date, week_start) VALUES (?,?,?,?,?,?)",
                    [(i, f"P{i % 3}", "T1", "A", w, w) for w, n in (("2026-01-05", 200), (WEEK, 50)) for i in range(n)])
    con.execute("ANALYZE")          # creates sqlite_stat1, as in the real snapshots
    con.commit(); con.close()

    def fresh():
        monkeypatch.setenv("SM_DB", str(db))
        monkeypatch.setenv("SM_OUT", str(out))
        monkeypatch.delitem(sys.modules, "screening_monitor.mcp_server", raising=False)
        m = importlib.import_module("screening_monitor.mcp_server")
        monkeypatch.setattr(m, "Screen", lambda wk: None)
        monkeypatch.setattr(m, "full_scan", lambda *a: FLAGS)       # the real detector needs far more weeks
        return m
    return fresh


@pytest.fixture()
def m(start):
    return start()


GOOD = {"claim": "50 orders", "sql": f"SELECT COUNT(*) FROM orders WHERE week_start = '{WEEK}'", "value": 50}


def finding(**k):
    return {**dict(title="Drop", level="territory", territory_ids=["T1"], provider_ids=[], test_types=["A"], direction="down",
                   label="data_problem", confidence="low", flag_ids=["F01"], what_changed="x", why_this_label="x",
                   evidence=[GOOD], alternative_explanation="x", next_check="x"), **k}


def submit(m, findings=(), dismissed=(), summary="s"):
    return m.submit_findings([m.Finding(**f) for f in findings], [m.Dismissed(flag_id=i, reason=r) for i, r in dismissed], summary)


def call(m, name, **args):
    """Call a tool the way a client does, through the MCP protocol."""
    async def go():
        async with Client(m.server) as c:
            return await c.call_tool(name, args)
    r = asyncio.run(go())
    return r.is_error, r.content[0].text


# --- tools and hints

def test_four_tools_with_explicit_hints(m):
    async def go():
        async with Client(m.server) as c:
            return (await c.list_tools()).tools
    got = {t.name: t.annotations and (t.annotations.read_only_hint, t.annotations.destructive_hint,
                                      t.annotations.idempotent_hint, t.annotations.open_world_hint) for t in asyncio.run(go())}
    read = (True, False, True, False)
    assert got == {"get_schema": read, "scan_week": read, "run_sql": read, "submit_findings": (False, False, False, False)}


def test_get_schema(m):
    text = m.get_schema()
    assert all(f"CREATE TABLE {t} " in text for t in ("orders", "providers", "load_log")) and "VIEW weekly_orders" in text
    assert m.NOTES in text and "sqlite_stat1" not in text


def test_scan_week_through_mcp(m):
    err, text = call(m, "scan_week")
    assert not err and json.loads(text) == {"review_week": WEEK, "flags": FLAGS}


# --- run_sql

def test_run_sql(m):
    assert call(m, "run_sql", sql=GOOD["sql"] + ";") == (False, "COUNT(*)\n50")
    assert m.run_sql("DELETE FROM orders").startswith("ERROR:")
    assert m.run_sql("SELECT COUNT(*) FROM orders") == "COUNT(*)\n250"


def test_run_sql_says_when_rows_are_left_out(m):
    text = m.run_sql("SELECT order_id FROM orders")
    assert text.endswith("\n(more rows not shown)") and len(text.splitlines()) == 202
    assert "more rows" not in m.run_sql("SELECT order_id FROM orders LIMIT 200")


def test_run_sql_cuts_long_output(m):
    note = "\n(output cut; select fewer columns or rows)"
    text = m.run_sql("SELECT printf('%60000s', 'x')")
    assert text.endswith(note) and len(text) == m.MAX_CHARS + len(note)


# --- evidence

@pytest.mark.parametrize("sql,value", [
    (GOOD["sql"], 50),
    ("SELECT COUNT(*) FROM orders", 250),                      # no named column is read: allowed as a plain row count
    ("select count(1) from ORDERS", 250),
    ("SELECT COUNT(*) FROM main.orders AS o", 250),
    ("SELECT COUNT(*) FROM weekly_orders", 6),
    ("WITH x AS (SELECT COUNT(*) n FROM orders) SELECT n FROM x", 250),
    (f"WITH x AS (SELECT provider_id p FROM orders WHERE week_start = '{WEEK}') SELECT COUNT(DISTINCT p) FROM x", 3),
    (f"SELECT SUM(orders) FROM weekly_orders WHERE week_start = '{WEEK}'", 50),
    (f"SELECT w.orders FROM weekly_orders w WHERE w.provider_id = 'P0' AND w.week_start = '{WEEK}'", 17)])
def test_real_evidence_passes(m, sql, value):
    assert m.check(m.Evidence(claim="c", sql=sql, value=value)) is None
    assert m.check(m.Evidence(claim="c", sql=sql, value=value + 1)) == "value not in query result"


@pytest.mark.parametrize("sql", [
    "SELECT 5", "SELECT 5 FROM orders", "SELECT 5 FROM weekly_orders", "SELECT 5 FROM Weekly_Orders AS w",
    "SELECT 5 WHERE EXISTS (SELECT 1 FROM orders)",
    "SELECT COUNT(*) + 4 FROM (SELECT 1)", "WITH x AS (SELECT 5 n) SELECT n FROM x",
    "WITH orders AS (SELECT 5 order_id) SELECT order_id FROM orders", "SELECT value FROM json_each('[5]')",
    "SELECT 5 FROM sqlite_master WHERE name = 'orders'", "SELECT 5 FROM sqlite_stat1 WHERE tbl = 'orders'"])
def test_constant_evidence_is_rejected(m, sql):
    assert m.query(m.DB, sql)[1][0] == (5,)                    # it runs and returns the number, but proves nothing
    assert "reads no data" in m.check(m.Evidence(claim="c", sql=sql, value=5))


def test_known_gap_constant_beside_a_real_filter(m):
    """Documented in SECURITY.md. If this starts failing, the gap is closed: update the docs."""
    assert m.check(m.Evidence(claim="c", sql=f"SELECT 987654 FROM orders WHERE week_start = '{WEEK}'", value=987654)) is None


# --- submit_findings

@pytest.mark.parametrize("findings,dismissed,problem", [
    ([], [], "flag F01 not handled"),
    ([finding(evidence=[{**GOOD, "value": 51}])], [], "value not in query result"),
    ([finding(evidence=[])], [], "no evidence"),
    ([finding(evidence=[{**GOOD, "sql": "SELECT 50"}])], [], "reads no data"),
    ([finding(evidence=[{**GOOD, "sql": "DROP TABLE orders"}])], [], "query failed"),
    ([finding(level="provider")], [], "needs provider_ids"),
    ([], [("F01", " \n")], "flag F01 dismissed without a reason"),
    ([finding(flag_ids=["F01", "F98"])], [], "flag F98 is not in the scan"),
    ([finding()], [("F99", "noise")], "flag F99 is not in the scan")])
def test_problems_are_sent_back(m, findings, dismissed, problem):
    text = submit(m, findings, dismissed)
    assert text.startswith("NOT ACCEPTED") and problem in text and text.count("\n- ") == 1
    assert not m.OUT.exists()


def test_accepted_once_then_refused(m):
    assert "NOT ACCEPTED" in submit(m)
    err, text = call(m, "submit_findings", findings=[finding()], dismissed=[{"flag_id": "F02", "reason": "old"}], summary="first")
    assert not err and text.startswith("ACCEPTED")
    saved = m.OUT.read_bytes()
    d = json.loads(saved)
    assert d["review_week"] == WEEK and d["summary"] == "first" and d["open_problems"] == [] and d["flags"] == FLAGS
    assert d["findings"][0]["evidence"][0]["verified"] is True
    for _ in range(5):                                         # also past the fourth attempt
        assert submit(m, [finding()], summary="second").startswith("REFUSED")
    assert m.OUT.read_bytes() == saved
    m.OUT.unlink()                                             # still refused if the file was moved away
    assert submit(m, [finding()]).startswith("REFUSED") and not m.OUT.exists()


def test_existing_file_is_not_overwritten(start):
    m = start()
    assert submit(m, [finding()]).startswith("ACCEPTED")
    saved, again = m.OUT.read_bytes(), start()                 # a new server process pointed at the same SM_OUT
    assert submit(again, [finding()], summary="second").startswith("REFUSED")
    assert m.OUT.read_bytes() == saved


def test_file_that_appears_during_submission_is_kept(m, monkeypatch):
    check = m.check
    monkeypatch.setattr(m, "check", lambda e: (m.OUT.write_text("other"), check(e))[1])
    assert submit(m, [finding()]).startswith("REFUSED") and m.OUT.read_text() == "other"


def test_fourth_attempt_is_saved_and_marked(m):
    bad = [finding(evidence=[GOOD, {**GOOD, "sql": "SELECT 50"}])]
    for _ in range(3):
        assert submit(m, bad).startswith("NOT ACCEPTED") and not m.OUT.exists()
    assert submit(m, bad).startswith("ACCEPTED")
    d = json.loads(m.OUT.read_text())
    assert [e["verified"] for e in d["findings"][0]["evidence"]] == [True, False]
    assert len(d["open_problems"]) == 1 and "reads no data" in d["open_problems"][0]
    assert submit(m, [finding()]).startswith("REFUSED")
