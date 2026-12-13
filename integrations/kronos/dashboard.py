import os
import sys
import tempfile
import subprocess
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="میز معاملات هوشمند", layout="wide")
st.markdown('<style>.stApp {direction:rtl;text-align:right;} [data-testid="stSidebar"] {direction:rtl;} input {direction:ltr;}</style>', unsafe_allow_html=True)
st.title("میز معاملات هوشمند | Kronos AI")
st.caption("نسخه پژوهشی • بدون اجرای سفارش • پیش‌بینی تضمین سود نیست")
symbol = st.selectbox("بازار", ["XAUUSD", "WTI", "EURUSD", "GBPUSD", "سایر"])
tf = st.selectbox("تایم‌فریم", ["M5","M15","H1","H4"])
horizon = st.selectbox("تعداد کندل آینده", [5,10,20])
history = st.file_uploader("کندل‌های بسته‌شده تاریخی (CSV)", type=["csv"], key="history")
future = st.file_uploader("زمان کندل‌های آینده طبق تقویم بروکر (CSV)", type=["csv"], key="future")
st.caption("ستون‌های تاریخچه: timestamps, open, high, low, close؛ زمان‌ها UTC. بازار و تایم‌فریم برچسب انتخابی هستند؛ فایل باید با آنها مطابقت داشته باشد.")
if history:
    try:
        df = pd.read_csv(history)
        df["timestamps"] = pd.to_datetime(df["timestamps"], utc=True)
        df = df.sort_values("timestamps")
        fig = go.Figure(go.Candlestick(x=df.timestamps,open=df.open,high=df.high,low=df.low,close=df.close,name="واقعی"))
        if st.button("اجرای پیش‌بینی واقعی Kronos", disabled=future is None):
            st.session_state.pop("forecast", None)
            with st.spinner("در حال اجرای مدل؛ بار اول ممکن است طولانی باشد"):
                with tempfile.TemporaryDirectory() as d:
                    root = Path(d)
                    (root/"history.csv").write_bytes(history.getvalue())
                    (root/"future.csv").write_bytes(future.getvalue())
                    kronos = os.environ.get("KRONOS_DIR")
                    if not kronos:
                        raise RuntimeError("KRONOS_DIR تنظیم نشده است")
                    cmd = [sys.executable,str(Path(__file__).with_name("forecast.py")),str(root/"history.csv"),"--future-csv",str(root/"future.csv"),"--kronos-dir",kronos,"--horizon",str(horizon),"--device",os.environ.get("KRONOS_DEVICE","cpu"),"--output",str(root/"forecast.csv")]
                    result = subprocess.run(cmd,capture_output=True,text=True,timeout=900)
                    if result.returncode:
                        raise RuntimeError("اجرای مدل ناموفق بود؛ گزارش سرور را بررسی کنید")
                    st.session_state["forecast"] = (history.getvalue(),future.getvalue(),symbol,tf,horizon,(root/"forecast.csv").read_bytes())
        saved = st.session_state.get("forecast")
        if saved and future and saved[:5] == (history.getvalue(),future.getvalue(),symbol,tf,horizon):
            pred = pd.read_csv(__import__("io").BytesIO(saved[5]))
            fig.add_trace(go.Candlestick(x=pred.timestamps,open=pred.open,high=pred.high,low=pred.low,close=pred.close,name="پیش‌بینی",opacity=0.65))
            st.metric("آخرین قیمت بسته‌شدن پیش‌بینی‌شده", f"{pred.close.iloc[-1]:.4f}")
            st.download_button("دریافت خروجی پیش‌بینی",saved[5],"forecast.csv","text/csv")
            st.dataframe(pred)
        fig.update_layout(template="plotly_dark",xaxis_rangeslider_visible=False)
        st.plotly_chart(fig,use_container_width=True)
    except Exception as exc:
        st.error("خطا در پردازش یا اجرای مدل: "+str(exc))
else:
    st.info("برای شروع فایل تاریخچه را بارگذاری کنید.")
