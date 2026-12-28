"""Read-only SQL for the agent: one SELECT, no attach/pragma/extension, row cap, time limit."""
import sqlite3
import time

import pandas as pd

ALLOWED = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION, getattr(sqlite3, "SQLITE_RECURSIVE", 33)}


def connect(path, seen=None):
    def allow(a, x, y, _, source):
        if seen is not None:
            seen.append((a, x, y, source))
        return sqlite3.SQLITE_OK if a in ALLOWED and str(y).lower() != "load_extension" else sqlite3.SQLITE_DENY
    con = sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True)
    con.set_authorizer(allow)
    con.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 1_000_000)      # no giant strings or blobs
    con.setlimit(sqlite3.SQLITE_LIMIT_SQL_LENGTH, 20_000)
    con.setlimit(sqlite3.SQLITE_LIMIT_ATTACHED, 0)
    return con


def query(path, sql, limit=200, seconds=20, seen=None):
    """Column names, rows, and whether rows were left out. SQLite's authorizer events are added to `seen` if given."""
    con = connect(path, seen)
    stop = time.monotonic() + seconds
    con.set_progress_handler(lambda: time.monotonic() > stop, 20_000)
    try:
        cur = con.execute(sql.strip().rstrip(";"))      # execute() itself refuses multiple statements
        if cur.description is None:
            raise ValueError("Only SELECT queries are allowed.")
        rows = cur.fetchmany(limit + 1)
        return [c[0] for c in cur.description], rows[:limit], len(rows) > limit
    finally:
        con.close()


def reads_data(path, seen):
    """Whether a query's authorizer events show it reading a named column of a real table or view, or counting its rows."""
    low = lambda v: str(v or "").lower()         # SQLite reports some names as typed in the query
    kind = dict(query(path, "SELECT lower(name), type FROM sqlite_master WHERE type IN ('table','view') AND name NOT LIKE 'sqlite_%'")[1])
    # Expanding a view reads its columns even for "SELECT 5 FROM view"; those events name the view as their source.
    own = [(a, low(x), low(y)) for a, x, y, source in seen if kind.get(low(source)) != "view"]
    cols = {y for a, x, y in own if a == sqlite3.SQLITE_READ and x in kind}
    # A table used without naming a column is reported as column "". That is fine for COUNT(*), not for "SELECT 5 FROM orders".
    return any(cols) or ("" in cols and any(a == sqlite3.SQLITE_FUNCTION and y == "count" for a, _, y in own))


def load_weekly(path):
    """Weekly counts and raw rows with integer week numbers, for the detector."""
    con = sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True)
    wk = pd.read_sql("SELECT provider_id, territory_id, test_type, week_start, orders AS n FROM weekly_orders", con)
    last = wk.week_start.max()
    rows = pd.read_sql("SELECT provider_id, territory_id, source_order_no, reported_date, week_start FROM orders WHERE week_start = ?",
                       con, params=(last,))
    con.close()
    weeks = pd.date_range(wk.week_start.min(), last, freq="W-MON").strftime("%Y-%m-%d")
    idx = {d: i for i, d in enumerate(weeks)}
    wk["week"], rows["week"] = wk.week_start.map(idx), rows.week_start.map(idx)
    return wk, rows, list(weeks)
