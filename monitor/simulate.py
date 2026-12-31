"""Synthetic machine telemetry with known failures (the ground truth the detectors are scored against)."""
from __future__ import annotations

import numpy as np
import pandas as pd

STEP_MIN = 5
PER_DAY = 24 * 60 // STEP_MIN
SENSORS = ["vibration", "temperature", "current", "pressure"]
# Faults with a precursor: duration of the degradation, in days.
GRADUAL = {"bearing": (3.0, 7.0), "overheat": (1.5, 3.0), "blockage": (0.6, 1.5)}
UNSEEN = {"seal_leak": (3.0, 6.0)}  # only used in the held-out set
REPAIR_STEPS = 8 * 60 // STEP_MIN


def simulate(seed: int, machines: int = 12, days: int = 60, unseen: bool = False):
    """Return (readings, failures). Same seed, same data."""
    rng = np.random.default_rng(seed)
    n = days * PER_DAY
    t = np.arange(n)
    start = pd.Timestamp("2027-01-01")
    kinds = dict(GRADUAL, **(UNSEEN if unseen else {}))
    frames, failures = [], []
    for m in range(machines):
        name = f"M{m + 1:02d}"
        ambient = 20 + 6 * np.sin(2 * np.pi * (t / PER_DAY - 0.3)) + rng.normal(0, 0.5, n)
        # Load changes with the product being run, every few hours.
        load = np.empty(n)
        i = 0
        while i < n:
            length = int(rng.integers(3, 10) * 60 / STEP_MIN)
            load[i:i + length] = rng.uniform(0.45, 1.0)
            i += length
        bias = rng.normal(0, 1, 4)  # each machine is a bit different
        sens = {
            "vibration": 2.0 + 0.15 * bias[0] + 1.2 * load + rng.normal(0, 0.18, n),
            "temperature": 35 + bias[1] + 22 * load + 0.6 * ambient + rng.normal(0, 0.9, n),
            "current": 8 + 0.4 * bias[2] + 14 * load + rng.normal(0, 0.45, n),
            "pressure": 4.0 + 0.1 * bias[3] + 2.0 * load + rng.normal(0, 0.10, n),
        }
        down = np.zeros(n, dtype=bool)
        cursor = int(rng.uniform(8, 20) * PER_DAY)
        while cursor < n:
            kind = "sudden" if rng.random() < 0.15 else str(rng.choice(list(kinds)))
            fail_at = cursor
            if kind != "sudden":
                lo, hi = kinds[kind]
                length = int(rng.uniform(lo, hi) * PER_DAY)
                begin = max(0, fail_at - length)
                ramp = np.linspace(0, 1, fail_at - begin) ** 2  # slow at first, fast at the end
                severity = rng.uniform(0.6, 1.3)
                seg = slice(begin, fail_at)
                if kind == "bearing":
                    sens["vibration"][seg] += 2.2 * severity * ramp
                    sens["temperature"][seg] += 3.0 * severity * ramp
                elif kind == "overheat":
                    sens["temperature"][seg] += 14 * severity * ramp
                    sens["current"][seg] += 0.8 * severity * ramp
                elif kind == "blockage":
                    sens["current"][seg] += 5.0 * severity * ramp
                    sens["pressure"][seg] += 1.0 * severity * ramp
                else:  # seal_leak
                    sens["pressure"][seg] -= 1.1 * severity * ramp
                    sens["current"][seg] -= 0.9 * severity * ramp
            if fail_at < n:
                failures.append({"machine": name, "time": start + pd.Timedelta(minutes=STEP_MIN * fail_at), "kind": kind})
                down[fail_at:fail_at + REPAIR_STEPS] = True
            cursor = fail_at + REPAIR_STEPS + int(rng.uniform(10, 25) * PER_DAY)
        # Harmless noise: short spikes that should not raise alarms.
        for s in SENSORS:
            idx = rng.integers(0, n, size=days // 6)
            sens[s][idx] += rng.uniform(3, 6, size=len(idx)) * sens[s].std() * 0.5
        planned = ((t % PER_DAY) < (6 * 60 // STEP_MIN)) & ((start.day_of_week + t // PER_DAY) % 7 == 6)  # Sundays, 00:00 to 06:00
        running = ~down & ~planned
        speed = np.where(running, np.clip(rng.normal(0.93, 0.04, n), 0.6, 1.0), 0.0)
        units = np.round(load * 40 * speed).astype(int)
        scrap = rng.binomial(units, 0.015)
        frame = pd.DataFrame({
            "machine": name, "time": start + pd.to_timedelta(t * STEP_MIN, unit="min"),
            "state": np.where(down, "failure", np.where(planned, "planned_stop", "running")),
            "load": np.where(running, load, 0.0), "ambient": ambient, "units": units,
            "ideal_units": np.where(running, np.round(load * 40), 0).astype(int), "scrap": scrap,
        })
        for s in SENSORS:
            frame[s] = np.where(running, sens[s], np.nan)
        frames.append(frame)
    fails = pd.DataFrame(failures, columns=["machine", "time", "kind"])
    return pd.concat(frames, ignore_index=True), fails
