"""OEE = availability x performance x quality, per machine and day."""
import pandas as pd


def oee(readings: pd.DataFrame) -> pd.DataFrame:
    r = readings.assign(day=readings.time.dt.date, planned=readings.state != "planned_stop", run=readings.state == "running")
    g = r.groupby(["machine", "day"])[["planned", "run", "units", "ideal_units", "scrap"]].sum().reset_index()
    g["availability"] = (g.run / g.planned.where(g.planned > 0)).fillna(0)
    g["performance"] = (g.units / g.ideal_units.where(g.ideal_units > 0)).fillna(0).clip(upper=1)
    g["quality"] = ((g.units - g.scrap) / g.units.where(g.units > 0)).fillna(0)
    g["oee"] = g.availability * g.performance * g.quality
    return g
