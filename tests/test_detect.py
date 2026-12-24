from screening_monitor.detect import Screen, full_scan
from screening_monitor.simulate import weekly


def test_obvious_problems_are_flagged(world):
    wk = weekly(world.orders)
    for kind in ("missing_feed", "partial_feed"):
        t = next(x for x in world.truth if x["kind"] == kind)
        flags = full_scan(Screen(wk[wk.week <= t["week"]]), world.orders, t["week"])
        assert any(f["territory"] == t["territories"][0] and f["direction"] == "down" for f in flags)


def test_no_peeking_at_later_weeks(world):
    wk, r = weekly(world.orders), world.review[4]
    a = Screen(wk[wk.week <= r]).scan()
    b = Screen(wk[wk.week <= r].copy()).scan(r)
    assert a == b
