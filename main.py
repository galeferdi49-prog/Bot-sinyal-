import yfinance as yf
import pandas as pd
import requests
import os

TOKEN = os.getenv("TELEGRAM_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

def get_rsi(symbol):
    df = yf.download(symbol, period="3mo", interval="1d", progress=False)
    if df.empty:
        return None, None
    close = pd.Series(df['Close'].to_numpy().flatten())
    delta = close.diff()
    gain = delta.where(delta > 0, 0).rolling(14).mean()
    loss = -delta.where(delta < 0, 0).rolling(14).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return float(close.iloc[-1]), float(rsi.iloc[-1])

def sinyal(rsi):
    if rsi < 30: return "BUY 🟢"
    if rsi > 70: return "SELL 🔴"
    return "WAIT 🟡"

assets = {
    "XAUUSD": "GC=F",
    "NVDA": "NVDA",
    "BTCUSD": "BTC-USD"
}

pesan = "📊 SINYAL AUTO\n\n"
for nama, sym in assets.items():
    harga, rsi = get_rsi(sym)
    if harga:
        pesan += f"{nama}: {sinyal(rsi)}\nHarga: {harga:.2f} | RSI: {rsi:.1f}\n\n"
    else:
        pesan += f"{nama}: Gagal ambil data\n\n"

pesan += "Jangan FOMO, tunggu sinyal BUY/SELL ya!"

url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
requests.post(url, data={"chat_id": CHAT_ID, "text": pesan})
print("Terkirim!")
