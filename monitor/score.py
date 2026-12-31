"""Turn scores into alarm episodes and judge them as a maintenance team would."""
from __future__ import annotations

import numpy as np
import pandas as pd

USEFUL = pd.Timedelta(hours=72)     # an alarm at most this long before a failure counts
MIN_LEAD = pd.Timedelta(hours=1)    # later than this there is no time to act
COOLDOWN = pd.Timedelta(hours=12)   # alarms closer than this are the same episode
MAX_FALSE_PER_MACHINE_MONTH = 1.0


def episodes(readings: pd.DataFrame, score: pd.Series, threshold: float) -> pd.DataFrame:
    hot = readings.loc[score > threshold, ["machine", "time"]]
    new = (hot.machine != hot.machine.shift()) | (hot.time.diff() > COOLDOWN)
    group = new.cumsum()
    return hot.groupby(group).agg(machine=("machine", "first"), start=("time", "min"), end=("time", "max")).reset_index(drop=True)


def _pieces(alarms: pd.DataFrame) -> pd.DataFrame:
    """Cut long episodes every USEFUL hours, so an alarm that never turns off pays for the time it warns of nothing."""
    out = [(a.machine, s, min(s + USEFUL, a.end)) for a in alarms.itertuples()
           for s in pd.date_range(a.start, a.end, freq=USEFUL) if s < a.end or s == a.start]
    return pd.DataFrame(out, columns=["machine", "start", "end"])


def evaluate(alarms: pd.DataFrame, failures: pd.DataFrame, machine_months: float) -> dict:
    alarms = _pieces(alarms)
    used = np.zeros(len(alarms), dtype=bool)
    detected, leads, by_kind = 0, [], {}
    for f in failures.itertuples():
        hit = ((alarms.machine == f.machine) & (alarms.end >= f.time - USEFUL) & (alarms.start <= f.time)).to_numpy()
        used |= hit
        total, got = by_kind.get(f.kind, (0, 0))
        ok = False
        if hit.any():
            first = max(alarms.start[hit].min(), f.time - USEFUL)
            if f.time - first >= MIN_LEAD:
                ok = True
                detected += 1
                leads.append((f.time - first).total_seconds() / 3600)
        by_kind[f.kind] = (total + 1, got + ok)
    return {"failures": len(failures), "detected": detected,
            "median_lead_hours": round(float(np.median(leads)), 1) if leads else None,
            "false_alarms": int((~used).sum()),
            "false_per_machine_month": round(float((~used).sum()) / machine_months, 2),
            "by_kind": by_kind}


def months(readings: pd.DataFrame) -> float:
    return len(readings) * 5 / 60 / 24 / 30


def pick_threshold(readings, failures, score) -> float:
    """Most failures detected while keeping false alarms within budget; ties go to fewer false alarms."""
    best = None
    for q in np.concatenate([np.linspace(0.80, 0.99, 20), np.linspace(0.991, 0.9999, 20)]):
        thr = float(score.quantile(q))
        r = evaluate(episodes(readings, score, thr), failures, months(readings))
        if r["false_per_machine_month"] > MAX_FALSE_PER_MACHINE_MONTH:
            continue
        key = (r["detected"], -r["false_alarms"], thr)
        if best is None or key > best[0]:
            best = (key, thr)
    return best[1] if best else float(score.max())
