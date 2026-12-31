"""Fit on one set, choose thresholds on a second, report on a third."""
from __future__ import annotations

from .detect import DETECTORS
from .score import episodes, evaluate, months, pick_threshold
from .simulate import simulate

SEEDS = {"train": 11, "validation": 22, "test": 33}


def fit_all(machines=12, days=60):
    train = simulate(SEEDS["train"], machines, days)
    val = simulate(SEEDS["validation"], machines, days)
    out = []
    for cls in DETECTORS:
        det = cls().fit(*train)
        thr = pick_threshold(*val, det.score(val[0]))
        out.append((det, thr, evaluate(episodes(val[0], det.score(val[0]), thr), val[1], months(val[0]))))
    return out


def test_set(fitted, machines=12, days=60):
    readings, failures = simulate(SEEDS["test"], machines, days, unseen=True)
    rows = []
    for det, thr, _ in fitted:
        alarms = episodes(readings, det.score(readings), thr)
        rows.append((det.name, evaluate(alarms, failures, months(readings)), alarms))
    return readings, failures, rows
