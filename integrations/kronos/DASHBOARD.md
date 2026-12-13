# Persian Kronos dashboard
Run from the repository root after installing the reviewed upstream Kronos dependencies in an isolated Python environment.
```bash
pip install -r integrations/kronos/dashboard-requirements.txt
export KRONOS_DIR=/absolute/path/to/Kronos
cd integrations/kronos
streamlit run dashboard.py --server.address 127.0.0.1
```
On Windows PowerShell use $env:KRONOS_DIR = "C:\path\to\Kronos".
Optional KRONOS_DEVICE=cuda:0. The model weights download on first inference.
Upload historical OHLC CSV and future timestamp CSV. No broker connection or orders. No fabricated forecasts. Do not expose publicly without authentication, TLS, resource limits and security review. Runtime inference and deployment have not been verified.
