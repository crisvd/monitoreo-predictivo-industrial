import pandas as pd
import pytest

from monitor.detect import HORIZON, ControlChart, mark
from monitor.oee import oee
from monitor.score import episodes, evaluate, pick_threshold
from monitor.simulate import simulate

T0 = pd.Timestamp("2027-01-10")


def alarms(*pairs):
    return pd.DataFrame([{"machine": "M01", "start": T0 + pd.Timedelta(hours=a), "end": T0 + pd.Timedelta(hours=b)} for a, b in pairs],
                        columns=["machine", "start", "end"])


FAIL = pd.DataFrame([{"machine": "M01", "time": T0 + pd.Timedelta(hours=100), "kind": "bearing"}])


def test_alarm_before_failure_counts():
    r = evaluate(alarms((60, 61)), FAIL, 1.0)
    assert (r["detected"], r["median_lead_hours"], r["false_alarms"]) == (1, 40.0, 0)


def test_alarm_far_too_early_is_false():
    r = evaluate(alarms((1, 2)), FAIL, 1.0)
    assert (r["detected"], r["false_alarms"]) == (0, 1)


def test_alarm_with_no_time_to_act_does_not_count():
    r = evaluate(alarms((99.5, 100)), FAIL, 1.0)
    assert (r["detected"], r["false_alarms"]) == (0, 0)


def test_alarm_on_for_weeks_cannot_claim_more_than_the_useful_window():
    r = evaluate(alarms((-500, 99)), FAIL, 1.0)
    assert r["median_lead_hours"] == 72.0


def test_episodes_merge_close_points():
    readings = pd.DataFrame({"machine": "M01", "time": [T0 + pd.Timedelta(hours=h) for h in (0, 1, 30)]})
    assert len(episodes(readings, pd.Series([2.0, 2.0, 2.0]), 1.0)) == 2


def test_simulation_is_reproducible_and_unseen_fault_is_held_out():
    a, fa = simulate(1, machines=3, days=40)
    b, _ = simulate(1, machines=3, days=40)
    pd.testing.assert_frame_equal(a, b)
    assert "seal_leak" not in set(fa.kind)
    assert "seal_leak" in set(simulate(1, machines=12, days=60, unseen=True)[1].kind)


def test_mark_is_strictly_before_the_failure():
    readings = pd.DataFrame({"machine": "M01", "time": [FAIL.time[0] - HORIZON, FAIL.time[0]]})
    assert list(mark(readings, FAIL, HORIZON)) == [True, False]


def test_scores_do_not_use_the_future():
    data, failures = simulate(3, machines=2, days=40)
    det = ControlChart().fit(data, failures)
    cut = data.time.min() + pd.Timedelta(days=25)
    early = data[data.time < cut]
    pd.testing.assert_series_equal(det.score(early), det.score(data)[early.index])


def test_threshold_respects_the_false_alarm_budget():
    data, failures = simulate(4, machines=4, days=40)
    score = ControlChart().fit(data, failures).score(data)
    thr = pick_threshold(data, failures, score)
    months = len(data) * 5 / 60 / 24 / 30
    assert evaluate(episodes(data, score, thr), failures, months)["false_per_machine_month"] <= 1.0


def test_oee_is_the_product_and_stays_in_range():
    data, _ = simulate(5, machines=2, days=20)
    o = oee(data)
    assert o.oee.between(0, 1).all()
    assert (o.oee - o.availability * o.performance * o.quality).abs().max() == pytest.approx(0)


def test_alarm_that_never_turns_off_is_mostly_false():
    r = evaluate(alarms((-620, 100)), FAIL, 1.0)  # 30 days on, one failure: ten 72 h pieces, two touch the window
    assert (r["detected"], r["false_alarms"]) == (1, 8)


def test_planned_stops_fall_on_sundays():
    data, _ = simulate(6, machines=1, days=20)
    assert set(data.time[data.state == "planned_stop"].dt.day_name()) == {"Sunday"}


def test_chart_works_without_a_bearing_failure(tmp_path, monkeypatch):
    from monitor import __main__ as cli
    (tmp_path / "reports").mkdir()
    monkeypatch.setattr(cli, "ROOT", tmp_path)
    data, _ = simulate(7, machines=1, days=20)
    cli.chart(data, FAIL.assign(kind="blockage"), [("control_chart", {}, alarms((60, 61)))])
    assert (tmp_path / "reports" / "example.png").exists()


def test_draws_table_adds_up_the_draws():
    from monitor.__main__ import LABELS
    from monitor.draws import table
    row = {"false": 0.5, "new": (4, 0), "sudden": (1, 0), "known": (10, 9)}
    out = table([[{**row, "detector": n} for n in LABELS], [{**row, "detector": n, "new": (2, 2), "false": 1.5} for n in LABELS]])
    assert "| 18/20 | 2/6 | 1 / 1 | 0/2 | 1.00 (1.50) | 1/2 |" in out
