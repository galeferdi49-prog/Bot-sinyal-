import yfinance as yf
import pandas as pd
import requests
import os

TOKEN = os.getenv("TELEGRAM_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

def get_data(symbol):
    df = yf.download(symbol, period="3mo", interval="1h", progress=False)
    if df.empty:
        return None, None, None, None
    close = pd.Series(df['Close'].to_numpy().flatten())
    high = pd.Series(df['High'].to_numpy().flatten())
    low = pd.Series(df['Low'].to_numpy().flatten())
    delta = close.diff()
    gain = delta.where(delta > 0, 0).rolling(14).mean()
    loss = -delta.where(delta < 0, 0).rolling(14).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return float(close.iloc[-1]), float(rsi.iloc[-1]), high, low

def sinyal(rsi, harga, high, low):
    # --- SNR Simpel ---
    lookback = 50
    resistance = high.iloc[-lookback:].max()
    support = low.iloc[-lookback:].min()
    tolerance = harga * 0.005
    near_support = abs(harga - support) <= tolerance
    near_resistance = abs(harga - resistance) <= tolerance

    signal = None
    if rsi < 30 and near_support:
        signal = "BUY"
    elif rsi > 70 and near_resistance:
        signal = "SELL"

    if signal == "BUY":
        tp = harga * 1.04
        sl = harga * 0.99
        return f"BUY ✅\nTP: {tp:.2f}\nSL: {sl:.2f}"
    elif signal == "SELL":
        tp = harga * 0.96
        sl = harga * 1.01
        return f"SELL 🔻\nTP: {tp:.2f}\nSL: {sl:.2f}"
    return "WAIT 🟡"

assets = {
    "BTC-USD": "Bitcoin",
    "ETH-USD": "Ethereum",
    "SOL-USD": "Solana",
}

for sym, nama in assets.items():
    harga, rsi, high, low = get_data(sym)
    if harga is None:
        continue
    pesan = sinyal(rsi, harga, high, low)
    requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage", data={"chat_id": CHAT_ID, "text": f"{nama} ({sym}) - {pesan}"})
    print(f"{nama}: {pesan}")
