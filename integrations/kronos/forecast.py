"""Research-only CSV forecast; never connects to a broker."""
import argparse
import sys
from pathlib import Path
import pandas as pd
import numpy as np

def main():
    p = argparse.ArgumentParser()
    p.add_argument("csv")
    p.add_argument("--kronos-dir", required=True)
    p.add_argument("--future-csv", required=True, help="CSV with future timestamps from the broker calendar")
    p.add_argument("--horizon", type=int, choices=[5,10,20], default=10)
    p.add_argument("--device", default="cpu")
    p.add_argument("--output", default="forecast.csv")
    args = p.parse_args()
    df = pd.read_csv(args.csv)
    future = pd.read_csv(args.future_csv)
    cols = ["open","high","low","close"]
    df["timestamps"] = pd.to_datetime(df["timestamps"], utc=True)
    df = df.sort_values("timestamps").tail(512).reset_index(drop=True)
    y = pd.to_datetime(future["timestamps"], utc=True).iloc[:args.horizon].reset_index(drop=True)
    if len(df)<64 or len(y)!=args.horizon or df.timestamps.duplicated().any() or not y.is_monotonic_increasing or y.duplicated().any() or y.iloc[0]<=df.timestamps.iloc[-1]:
        raise ValueError("Invalid history or future timestamps")
    cols += [c for c in ["volume","amount"] if c in df]
    x = df[cols].apply(pd.to_numeric, errors="raise")
    if not np.isfinite(x.to_numpy()).all():
        raise ValueError("Non-finite market data")
    if ((x.high < x[["open","close","low"]].max(axis=1)) | (x.low > x[["open","close","high"]].min(axis=1))).any():
        raise ValueError("Invalid OHLC")
    sys.path.insert(0, str(Path(args.kronos_dir).resolve()))
    from model import Kronos, KronosTokenizer, KronosPredictor
    tokenizer = KronosTokenizer.from_pretrained("NeoQuasar/Kronos-Tokenizer-base")
    model = Kronos.from_pretrained("NeoQuasar/Kronos-base")
    predictor = KronosPredictor(model, tokenizer, device=args.device, max_context=512)
    pred = predictor.predict(df=x, x_timestamp=df.timestamps, y_timestamp=y, pred_len=args.horizon, T=1.0, top_p=0.9, sample_count=5)
    pred.index.name = "timestamps"
    pred.to_csv(args.output)
    print("Research forecast saved; not a trading signal.")

if __name__ == "__main__":
    main()
