"""Four detectors. Each turns telemetry into a score (higher = more suspicious); thresholds are chosen elsewhere."""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, IsolationForest

from .simulate import SENSORS

PRE_FAILURE = pd.Timedelta(days=7)
HORIZON = pd.Timedelta(hours=48)


def mark(readings: pd.DataFrame, failures: pd.DataFrame, before: pd.Timedelta) -> np.ndarray:
    """True for rows inside the `before` window that precedes a failure of the same machine."""
    out = np.zeros(len(readings), dtype=bool)
    for f in failures.itertuples():
        out |= ((readings.machine == f.machine) & (readings.time >= f.time - before) & (readings.time < f.time)).to_numpy()
    return out


class Threshold:
    """What many plants do today: one fixed limit per sensor, taken from healthy data."""
    name = "fixed_threshold"

    def fit(self, readings, failures):
        healthy = readings[(readings.state == "running") & ~mark(readings, failures, PRE_FAILURE)]
        self.mean, self.std = healthy[SENSORS].mean(), healthy[SENSORS].std()
        return self

    def score(self, readings):
        z = ((readings[SENSORS] - self.mean) / self.std).abs().max(axis=1)
        return _smooth(readings, z)


class Residuals:
    """Shared step: how far each sensor is from what load and ambient temperature explain, per machine."""

    def fit(self, readings, failures):
        healthy = readings[(readings.state == "running") & ~mark(readings, failures, PRE_FAILURE)]
        x = self._x(healthy)
        self.coef = {s: np.linalg.lstsq(x, healthy[s].to_numpy(), rcond=None)[0] for s in SENSORS}
        res = self._raw(healthy)
        self.std = res.std()
        return self

    @staticmethod
    def _x(r):
        return np.column_stack([np.ones(len(r)), r.load, r.ambient])

    def _raw(self, r):
        x = self._x(r)
        return pd.DataFrame({s: r[s].to_numpy() - x @ self.coef[s] for s in SENSORS}, index=r.index)

    def transform(self, readings):
        res = self._raw(readings) / self.std
        # Remove each machine's own offset, estimated from its first 5 days (assumed healthy at commissioning).
        first = readings.time < readings.time.min() + pd.Timedelta(days=5)
        offset = res[first].groupby(readings.machine[first]).median()
        res = res - offset.reindex(readings.machine).set_axis(res.index)
        smooth = res.groupby(readings.machine).transform(lambda c: c.ewm(halflife=24, ignore_na=True).mean())
        return smooth.where(readings.state == "running")


class ControlChart:
    """Statistical process control: smoothed residuals against their healthy variation (EWMA chart)."""
    name = "control_chart"

    def fit(self, readings, failures):
        self.res = Residuals().fit(readings, failures)
        smooth = self.res.transform(readings)
        healthy = (readings.state == "running") & ~mark(readings, failures, PRE_FAILURE)
        self.std = smooth[healthy].std()
        return self

    def score(self, readings):
        return (self.res.transform(readings) / self.std).abs().max(axis=1)


class Forest:
    """Unsupervised: learns what healthy looks like, with no failure examples."""
    name = "isolation_forest"

    def fit(self, readings, failures):
        self.res = Residuals().fit(readings, failures)
        x = self.res.transform(readings)
        healthy = (readings.state == "running") & ~mark(readings, failures, PRE_FAILURE)
        self.model = IsolationForest(n_estimators=100, random_state=0).fit(x[healthy].dropna())
        return self

    def score(self, readings):
        x = self.res.transform(readings)
        out = pd.Series(np.nan, index=readings.index)
        ok = x.notna().all(axis=1)
        out[ok] = -self.model.score_samples(x[ok])
        return _smooth(readings, out)


class Supervised:
    """Learns from labelled past failures: will this machine fail within 48 hours?"""
    name = "supervised"

    def fit(self, readings, failures):
        self.res = Residuals().fit(readings, failures)
        x = self._features(readings)
        ok = (readings.state == "running") & x.notna().all(axis=1)
        self.model = HistGradientBoostingClassifier(max_depth=3, max_iter=120, learning_rate=0.05, random_state=0)
        self.model.fit(x[ok], mark(readings, failures, HORIZON)[ok])
        return self

    def _features(self, readings):
        smooth = self.res.transform(readings)
        trend = smooth - smooth.groupby(readings.machine).shift(288)  # change over one day
        return pd.concat([smooth, trend.fillna(0).add_suffix("_trend")], axis=1)

    def score(self, readings):
        x = self._features(readings)
        out = pd.Series(np.nan, index=readings.index)
        ok = x.notna().all(axis=1)
        out[ok] = self.model.predict_proba(x[ok])[:, 1]
        return _smooth(readings, out)


def _smooth(readings, score):
    """One hour of persistence, so a single spike does not raise an alarm."""
    return score.groupby(readings.machine).transform(lambda c: c.rolling(12, min_periods=12).median())


DETECTORS = [Threshold, ControlChart, Forest, Supervised]
