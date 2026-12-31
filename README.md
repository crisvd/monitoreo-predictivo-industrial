# Industrial predictive monitoring

[![ci](https://github.com/crisvd/monitoreo-predictivo-industrial/actions/workflows/ci.yml/badge.svg)](https://github.com/crisvd/monitoreo-predictivo-industrial/actions/workflows/ci.yml)

[Versión en español](README.es.md)

**Can we warn that a machine is going to fail, early enough to act and without crying wolf?**

Twelve simulated machines report vibration, temperature, current and pressure every 5 minutes. Four detectors are compared under the same rule: at most one false alarm per machine per month, with thresholds chosen on one data set and frozen before the test.

![Vibration before a bearing failure](reports/example.png)

## Result: 12 independent draws

Each draw has its own training, validation and test data. The test data adds a fault type (`seal_leak`) that no detector ever saw.

| Detector | Known faults | New fault | Draws over the false alarm budget |
|---|---|---|---|
| Fixed limits (common practice) | 218/296 | 74/88 | 2 of 12 |
| **Control chart (EWMA)** | **292/296** | **88/88** | 1 of 12 (1.04 against a limit of 1) |
| Isolation Forest | 293/296 | 26/88 | 0 of 12 |
| Supervised (fails within 48 h?) | 296/296 | **1/88** | 0 of 12 |

**What this says**
- **The simplest statistical method was the best overall.** The control chart matched the machine learning models on known faults and was the only one to catch every new fault.
- **The supervised model is perfect on what it was shown and blind to the rest**: 296 of 296 known faults, 1 of 88 new ones.
- **Isolation Forest is all or nothing**: it caught every new fault in 4 draws and none in the other 8. Testing it once would tell you whatever that draw happened to say.
- Sudden failures, with no warning signs, were practically never caught (at most 1 of 57).

**A mistake worth reading.** The first version of this project used a single draw and concluded that no detector wins. Correcting an unrelated bug (the weekly stop fell on the wrong weekday) changed the random draw, and Isolation Forest went from 0/9 to 9/9 new faults. That is why the experiment is now repeated 12 times.

Full tables: [12 draws](reports/draws.md) · [one draw in detail](reports/results.md).

## Quick start

```bash
python -m venv .venv
.venv/Scripts/activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m monitor             # one draw in detail: reports/ and data/powerbi/*.csv
python -m monitor.draws       # the 12 draws above (about a minute on 4 cores)
```

[Manual](docs/MANUAL.md) · [Why each decision](docs/DECISIONES.md) · [Power BI dashboard](docs/POWERBI.md) (Spanish)

## Limits

- **All data is simulated**, and the same author wrote the simulator and the detectors. This shows the method, not performance on a real plant.
- Detectors assume the first 5 days of each machine are healthy.
- Every detector, including the unsupervised ones, uses past failure dates to leave the days before a failure out of its "healthy" data.
- The simulator makes load affect the sensors in a straight line, which is exactly what the control chart assumes. On a real plant its advantage could shrink.
- The Power BI dashboard is documented; no `.pbix` file is included.

MIT license. Built with AI assistance: see [AI-USAGE.md](AI-USAGE.md).
