# Industrial predictive monitoring

[![ci](https://github.com/crisvd/monitoreo-predictivo-industrial/actions/workflows/ci.yml/badge.svg)](https://github.com/crisvd/monitoreo-predictivo-industrial/actions/workflows/ci.yml)

[Versión en español](README.es.md)

**Can we warn that a machine is going to fail, early enough to act and without crying wolf?**

Twelve simulated machines report vibration, temperature, current and pressure every 5 minutes. Four detectors are compared under the same rule: at most one false alarm per machine per month, with thresholds chosen on one data set and frozen before the test.

![Vibration before a bearing failure](reports/example.png)

## Result on unseen data

The test set uses a new seed and adds a fault type (`seal_leak`) that no detector saw.

| Detector | Failures caught | Median warning | False alarms / machine-month | Unseen fault |
|---|---|---|---|---|
| Fixed limits (common practice) | 32/37 | 29.5 h | 1.54 | 9/9 |
| Control chart (EWMA) | 34/37 | 67.1 h | 1.88 | 9/9 |
| Isolation Forest | 23/37 | 22.3 h | 0.12 | **0/9** |
| Supervised (fails within 48 h?) | 25/37 | 49.6 h | 0.71 | **0/9** |

**What this says**
- On validation, Isolation Forest looked best: 33/38 with zero false alarms. On the test set it missed **every** new fault. Picking a model on validation alone would have been a mistake.
- The two methods that caught the new fault **broke the false alarm budget** they were tuned for.
- Sudden failures, with no warning signs, were almost never caught (at most 1 of 4). No sensor model can predict what leaves no trace.
- No detector wins. A sensible next step is to combine a quiet model with a simple statistical net, and test it on a **new** seed.

Full tables: [reports/results.md](reports/results.md).

## Quick start

```bash
python -m venv .venv
.venv/Scripts/activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m monitor             # reports/ and data/powerbi/*.csv
```

[Manual](docs/MANUAL.md) · [Why each decision](docs/DECISIONES.md) · [Power BI dashboard](docs/POWERBI.md) (Spanish)

## Limits

- **All data is simulated**, and the same author wrote the simulator and the detectors. This shows the method, not performance on a real plant.
- Detectors assume the first 5 days of each machine are healthy.
- Every detector, including the unsupervised ones, uses past failure dates to leave the days before a failure out of its "healthy" data.
- One validation seed and one test seed: the counts would move with another draw.
- The Power BI dashboard is documented; no `.pbix` file is included.

MIT license. Built with AI assistance: see [AI-USAGE.md](AI-USAGE.md).
