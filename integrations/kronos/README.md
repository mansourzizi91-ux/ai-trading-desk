# Kronos research integration

This repository is a catalog of trading tools, not a running dashboard application. This standalone adapter generates forecast CSV files for a future dashboard. No order execution, broker credentials or live connection.

## Setup (Python 3.10+)

Review upstream code and dependencies before execution. Use an isolated environment.

```bash
git clone https://github.com/shiyu-coder/Kronos.git
python -m venv .venv
source .venv/bin/activate
pip install -r Kronos/requirements.txt
python integrations/kronos/forecast.py history.csv --kronos-dir Kronos --future-csv future.csv --horizon 10
```

On Windows activate with .venv\Scripts\activate. The first run downloads model weights. For reproducibility pin reviewed upstream commits and model revisions before production use.

History CSV: timestamps,open,high,low,close; optional volume,amount. Use closed candles only, UTC timestamps and one instrument/timeframe per file. Future CSV: timestamps from the actual market calendar, excluding closures. Supported horizons: 5, 10, 20. CPU default; use --device cuda:0 if supported. Output forecast.csv contains model estimates, not observed prices or calibrated probabilities.

Validate on independent walk-forward data against a last-close baseline before any use. No performance claims. MT5 feed, UI, deployment and runtime tests are not included.

Upstream: https://github.com/shiyu-coder/Kronos (MIT).
Paper: https://arxiv.org/abs/2508.02739
