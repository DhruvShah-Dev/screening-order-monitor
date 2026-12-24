"""Read-only SQL for the agent: one SELECT, no attach/pragma/extension, row cap, time limit."""
import sqlite3
import time

import pandas as pd

ALLOWED = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION, getattr(sqlite3, "SQLITE_RECURSIVE", 33)}


def connect(path):
    con = sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True)
    con.set_authorizer(lambda a, x, y, *_: sqlite3.SQLITE_OK
                       if a in ALLOWED and str(y).lower() != "load_extension" else sqlite3.SQLITE_DENY)
    con.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 1_000_000)      # no giant strings or blobs
    con.setlimit(sqlite3.SQLITE_LIMIT_SQL_LENGTH, 20_000)
    con.setlimit(sqlite3.SQLITE_LIMIT_ATTACHED, 0)
    return con


def query(path, sql, limit=200, seconds=20):
    con = connect(path)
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
