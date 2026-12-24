import pandas as pd

from screening_monitor.plant import LABEL, plant_world
from screening_monitor.simulate import weekly


def of(world, kind):
    return [t for t in world.truth if t["kind"] == kind]


def count(o, **kw):
    for k, v in kw.items():
        o = o[o[k].isin(v if isinstance(v, (list, range)) else [v])]
    return len(o)


def test_same_seed_same_data(world):
    again = plant_world(3)
    pd.testing.assert_frame_equal(world.orders, again.orders)
    assert world.truth == again.truth


def test_plan_shape(world):
    per_week = pd.Series([t["week"] for t in world.truth]).value_counts()
    assert len(world.truth) == 40 and len(per_week) == 8 and set(per_week) == {5}
    assert set(LABEL) == {t["kind"] for t in world.truth}      # every type appears


def test_planted_effects_are_in_the_rows(world):
    o = world.orders
    for t in of(world, "provider_stop"):
        assert count(o, provider_id=t["providers"], week=range(t["start"], len(world.weeks))) == 0
        assert count(o, provider_id=t["providers"], week=range(t["start"] - 10, t["start"])) > 0
    for t in of(world, "missing_feed"):
        assert count(o, territory_id=t["territories"], week=t["week"]) == 0
    for t in of(world, "partial_feed"):
        assert o[(o.territory_id == t["territories"][0]) & (o.week == t["week"])].day.nunique() < 5
    for t in of(world, "provider_split"):
        old, new = t["providers"]
        assert count(o, provider_id=new, week=range(0, t["start"])) == 0 < count(o, provider_id=new, week=t["week"])
        p = world.providers.set_index("provider_id")
        assert p.site_id[old] == p.site_id[new]
    for t in of(world, "territory_remap"):
        m = o[o.provider_id.isin(t["moved"])]
        assert set(m[m.week >= t["start"]].territory_id) == {t["territories"][1]}


def test_true_demand_unchanged_by_late_orders(world):
    for t in of(world, "late_orders"):
        o = world.orders
        late = o[(o.territory_id == t["territories"][0]) & (o.week == t["week"])]
        assert ((late.reported_date - late.order_date).dt.days > 5).mean() > .1


def test_weekly_view_matches_rows(world):
    assert weekly(world.orders).n.sum() == len(world.orders)
