import sqlite3
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from screening_monitor import DATA, REPORTS

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.skipif(not list(REPORTS.glob("s*/*/findings.json")) or not list(DATA.glob("*.db")), reason="needs an agent run")
def test_decisions_are_saved(tmp_path, monkeypatch):
    store = tmp_path / "r.sqlite"
    src = (ROOT / "app.py").read_text(encoding="utf-8").replace('DATA / "reviews.sqlite"', f"Path({str(store)!r})")
    app = tmp_path / "app.py"
    app.write_text(src.replace("Path(__file__).parent", f"Path({str(ROOT)!r})"), encoding="utf-8")
    at = AppTest.from_file(str(app), default_timeout=60).run()
    assert not at.exception
    for n, decision in enumerate(["Approve", "Reject"]):
        at.radio[n].set_value(decision)
        at.button[n].click().run()
        assert not at.exception
    rows = sqlite3.connect(store).execute("SELECT finding, decision FROM reviews ORDER BY finding").fetchall()
    assert rows == [(0, "Approve"), (1, "Reject")]
