"""Review screen: streamlit run app.py"""
import json
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent / "src"))
from screening_monitor import DATA, REPORTS                           # noqa: E402
from screening_monitor.db import snapshot_path                        # noqa: E402
from screening_monitor.report import BANNER, NAMES, headline          # noqa: E402

# Reviewer decisions live in their own file; the order database is never written to.
REVIEWS = DATA / "reviews.sqlite"
COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600"]

st.set_page_config(page_title="Screening order review", layout="wide")


def reviews():
    con = sqlite3.connect(REVIEWS)
    con.execute("""CREATE TABLE IF NOT EXISTS reviews (reviewed_at TEXT, seed INT, week TEXT, finding INT, title TEXT,
                   agent_label TEXT, decision TEXT, final_label TEXT, note TEXT)""")
    return con


@st.cache_data
def series(seed, week, column, ids, tests):
    marks = ",".join("?" * len(ids))
    q = f"SELECT week_start, {column} AS who, SUM(orders) AS orders FROM weekly_orders WHERE {column} IN ({marks})"
    args = list(ids)
    if tests:
        q += f" AND test_type IN ({','.join('?' * len(tests))})"
        args += tests
    con = sqlite3.connect(f"file:{snapshot_path(seed, week).as_posix()}?mode=ro", uri=True)
    d = pd.read_sql(q + " GROUP BY 1, 2", con, params=args)
    con.close()
    weeks = pd.date_range(end=week, periods=52, freq="W-MON").strftime("%Y-%m-%d")
    return d.pivot(index="week_start", columns="who", values="orders").reindex(index=weeks, columns=list(ids)).fillna(0)


def chart(d, week):
    fig = go.Figure()
    for color, name in zip(COLORS, d.columns):
        fig.add_scatter(x=d.index, y=d[name], name=name, mode="lines", line=dict(color=color, width=2),
                        hovertemplate="%{y:,.0f} orders")
        fig.add_scatter(x=[week], y=[d[name].iloc[-1]], mode="markers", marker=dict(color=color, size=9),
                        showlegend=False, hoverinfo="skip")
    fig.update_layout(height=260, margin=dict(l=0, r=10, t=10, b=0), hovermode="x unified",
                      showlegend=len(d.columns) > 1, legend=dict(orientation="h", y=1.15),
                      yaxis=dict(rangemode="tozero", title="Orders per week"), xaxis=dict(type="date", showgrid=False))
    return fig


runs = sorted(REPORTS.glob("s*/*/findings.json"), reverse=True)
if not runs:
    st.info("No drafts yet. Run: python -m screening_monitor.agent")
    st.stop()
pick = st.sidebar.selectbox("Review week", runs, format_func=lambda p: f"{p.parent.name} (dataset {p.parent.parent.name[1:]})")
week, seed = pick.parent.name, int(pick.parent.parent.name[1:])
d = json.loads(pick.read_text())
if not snapshot_path(seed, week).exists():
    st.error(f"Database for this week is missing. Run: python -m screening_monitor.db {seed}")
    st.stop()

st.title(f"Screening orders, week of {week}")
st.warning(BANNER)
now, avg = headline(seed, week)
a, b = st.columns([1, 3])
a.metric("Orders as loaded", f"{now:,}", f"{now / avg - 1:+.1%} vs. previous 4 weeks")
b.markdown(d["summary"])

con = reviews()
done = pd.read_sql("SELECT * FROM reviews WHERE seed = ? AND week = ? ORDER BY reviewed_at", con, params=(seed, week))
latest = done.groupby("finding").last() if len(done) else done
st.sidebar.metric("Reviewed", f"{len(latest)} of {len(d['findings'])}")

for i, f in enumerate(d["findings"]):
    with st.container(border=True):
        st.subheader(f["title"])
        st.caption(f"{NAMES[f['label']]} · {f['confidence']} confidence · {', '.join(f['provider_ids'] or f['territory_ids'])}")
        left, right = st.columns([3, 2])
        ids = f["provider_ids"] or f["territory_ids"]
        col = "provider_id" if f["provider_ids"] else "territory_id"
        tests = f["test_types"] if set(f["test_types"]) <= {"FOBT", "FIT", "MAMMO", "COLO"} else []
        data = series(seed, week, col, tuple(ids[:4]), tests)
        left.plotly_chart(chart(data, week), key=f"c{i}")
        if len(ids) > 4:
            left.caption(f"Showing the first 4 of {len(ids)}.")
        with left.expander("Weekly numbers"):
            st.dataframe(data.iloc[::-1])
        right.markdown(f["what_changed"])
        right.markdown(f"**Why:** {f['why_this_label']}")
        right.markdown(f"**Could also be:** {f['alternative_explanation']}")
        right.markdown(f"**Next check:** {f['next_check']}")
        with st.expander("Evidence and queries"):
            for e in f["evidence"]:
                st.markdown(f"{'✓ value re-checked' if e['verified'] else '⚠ not verified'}: {e['claim']}")
                st.code(e["sql"], language="sql")
        with st.form(f"f{seed}{week}{i}"):
            x, y, z = st.columns([1, 1, 2])
            decision = x.radio("Decision", ["Approve", "Edit", "Reject"], horizontal=True)
            label = y.selectbox("Final label", list(NAMES), index=list(NAMES).index(f["label"]), format_func=NAMES.get)
            note = z.text_input("Note")
            if st.form_submit_button("Save decision"):
                con.execute("INSERT INTO reviews VALUES (?,?,?,?,?,?,?,?,?)",
                            (datetime.now().isoformat(timespec="seconds"), seed, week, i, f["title"], f["label"], decision, label, note))
                con.commit()
                st.rerun()
        if len(latest) and i in latest.index:
            r = latest.loc[i]
            st.success(f"{r.decision}: {NAMES[r.final_label]}. {r.note or ''} ({r.reviewed_at})")

st.sidebar.caption("Demonstration only. Not medical, legal or business advice. Do not load patient data. See DISCLAIMER.md.")
if d["dismissed"]:
    st.subheader("Looked at and set aside")
    who = {x["flag_id"]: x["provider"] or x["territory"] for x in d["flags"]}
    st.table(pd.DataFrame([{"Where": who.get(x["flag_id"], x["flag_id"]), "Reason": x["reason"]} for x in d["dismissed"]]))
