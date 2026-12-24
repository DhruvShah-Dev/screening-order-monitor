from screening_monitor.score import score, wilson


def t(i, **k):
    return {**dict(anomaly_id=i, week=10, kind="x", label="data_problem", size="small", level="territory", has_trace=False,
                   territories=["T1"], providers=[], direction="down", start=10, end=10), **k}


def f(**k):
    return {**dict(level="territory", territories=["T1"], providers=[], direction="down", label="data_problem"), **k}


def test_hand_worked_example():
    truth = [t("A"), t("B", territories=["T2"]), t("C", level="provider", providers=["P1"], territories=["T3"], label="business_signal")]
    found = {10: [f(), f(level="provider", territories=["T3"], providers=["P1"]),   # A right; C caught, wrong label
                  f(territories=["T4"]),                                            # false alarm
                  f(territories=["T2"], direction="up")]}                           # wrong direction: not a catch
    rows, false = score(found, truth)
    r = {x["anomaly_id"]: x for x in rows}
    assert r["A"]["correct"] and r["C"]["caught"] and not r["C"]["correct"] and not r["B"]["caught"]
    assert len(false[10]) == 1


def test_conflicting_labels_earn_nothing():
    rows, _ = score({10: [f(), f(label="business_signal")]}, [t("A")])
    assert rows[0]["caught"] and not rows[0]["correct"]


def test_aftermath_is_neutral_but_later_weeks_are_not():
    _, false = score({12: [f(direction="up")], 20: [f()]}, [t("A")])
    assert len(false[12]) == 0 and len(false[20]) == 1


def test_early_catch_of_gradual_decline_counts():
    rows, _ = score({7: [f()]}, [t("A", kind="territory_decline", start=2)])
    assert rows[0]["caught"]


def test_wilson():
    lo, hi = wilson(8, 10)
    assert .48 < lo < .50 and .94 < hi < .95
