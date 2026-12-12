from app import PERIODS, build, kpis, runs


def test_every_period_builds():
    for days in PERIODS.values():
        cards, *figs = build(days)
        assert len(cards) == 5 and len(figs) == 3


def test_kpis_match_source_totals():
    assert dict(kpis(runs))["Runs"] == str(len(runs))
    assert kpis(runs.iloc[0:0]) == [("Runs", "0")]
