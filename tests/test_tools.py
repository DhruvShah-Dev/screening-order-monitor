import sqlite3

import pytest

from screening_monitor import TRUTH, sqltool
from screening_monitor.db import SCHEMA, VIEW


@pytest.fixture()
def db(tmp_path):
    p = tmp_path / "t.db"
    con = sqlite3.connect(p)
    con.executescript(SCHEMA + VIEW)
    con.executemany("INSERT INTO orders(provider_id, week_start) VALUES (?, ?)", [("P", "2026-01-05")] * 300)
    con.commit(); con.close()
    return p


def test_select_works_and_is_capped(db):
    cols, rows, more = sqltool.query(db, "SELECT * FROM orders;")
    assert len(rows) == 200 and more
    assert sqltool.query(db, "WITH x AS (SELECT COUNT(*) n FROM orders) SELECT n FROM x")[1] == [(300,)]


@pytest.mark.parametrize("sql", [
    "DELETE FROM orders", "DROP TABLE orders", "INSERT INTO orders(provider_id) VALUES ('x')",
    "UPDATE orders SET provider_id='x'", "CREATE TABLE z(a)", "PRAGMA writable_schema=1",
    "ATTACH DATABASE 'other.db' AS o", "SELECT 1; DELETE FROM orders", "SELECT load_extension('x')"])
def test_anything_else_is_refused(db, sql):
    with pytest.raises((sqlite3.Error, sqlite3.Warning, ValueError)):
        sqltool.query(db, sql)
    assert sqltool.query(db, "SELECT COUNT(*) FROM orders")[1] == [(300,)]


def test_runaway_query_is_stopped(db):
    with pytest.raises(sqlite3.OperationalError):
        sqltool.query(db, "SELECT COUNT(*) FROM orders a, orders b, orders c, orders d", seconds=.5)


def test_answer_key_is_out_of_reach(db):
    """No tool takes a path, and SQL cannot read files; the schema has no trace of the key."""
    for sql in (f"SELECT readfile('{(TRUTH / 'answer_key_s1.json').as_posix()}')", "SELECT * FROM truth", "SELECT * FROM anomalies"):
        with pytest.raises(sqlite3.Error):
            sqltool.query(db, sql)
    assert not any(w in SCHEMA.lower() for w in ("anomal", "truth", "planted"))


def test_giant_values_are_refused(db):
    with pytest.raises(sqlite3.Error):
        sqltool.query(db, "SELECT length(randomblob(50000000))")


@pytest.mark.parametrize("seed,week", [(1, "../../x"), (1, "2026-01-05' OR 1=1"), ("1/..", "2026-01-05")])
def test_paths_and_dates_are_validated(seed, week):
    from screening_monitor.db import snapshot_path
    with pytest.raises(ValueError):
        snapshot_path(seed, week)
