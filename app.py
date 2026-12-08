import requests
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="EUR/USD Signal", layout="wide")
st.title("EUR/USD 1 Minute Signal")

API_KEY = st.secrets["API_KEY"]

@st.cache_data(ttl=55)
def get_data():
    url = "https://api.twelvedata.com/time_series"
    params = {"apikey": API_KEY, "symbol": "EUR/USD",
              "interval": "1min", "outputsize": 40}
    data = requests.get(url, params=params).json()
    df = pd.DataFrame(data["values"])
    for c in ["open", "high", "low", "close"]:
        df[c] = df[c].astype(float)
    df = df.iloc[::-1].reset_index(drop=True)
    df["EMA9"] = df["close"].ewm(span=9, adjust=False).mean()
    df["EMA21"] = df["close"].ewm(span=21, adjust=False).mean()
    return df

def get_signal(df):
    last, prev = df.iloc[-1], df.iloc[-2]
    if last["EMA9"] > last["EMA21"] and last["close"] > prev["close"]:
        return "UP"
    if last["EMA9"] < last["EMA21"] and last["close"] < prev["close"]:
        return "DOWN"
    return "SKIP"

df = get_data()
signal = get_signal(df)

st.header("Next 1 minute signal: " + signal)

fig = go.Figure(data=[go.Candlestick(
    x=df["datetime"], open=df["open"], high=df["high"],
    low=df["low"], close=df["close"], name="Price")])
fig.add_trace(go.Scatter(x=df["datetime"], y=df["EMA9"], name="EMA9"))
fig.add_trace(go.Scatter(x=df["datetime"], y=df["EMA21"], name="EMA21"))
fig.update_layout(xaxis_rangeslider_visible=False, height=500)
st.plotly_chart(fig, use_container_width=True)

st.caption("For learning and demo testing only. Not financial advice.")
