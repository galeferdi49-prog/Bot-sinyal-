import os
import time
import requests
import yfinance as yf

TOKEN = os.getenv("TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

COINS = {
    "BTC": "BTC-USD",
    "ETH": "ETH-USD",
    "SOL": "SOL-USD",
}

def sinyal(harga, high, low):
    lookback = 50
    res = high.iloc[-lookback:].max()
    sup = low.iloc[-lookback:].min()
    tol = harga * 0.005
    near_sup = abs(harga - sup) <= tol
    near_res = abs(harga - res) <= tol

    if near_sup:
        tp = harga * 1.04
        sl = harga * 0.99
        return (
            f"BUY ✅ GAS CUY!\n"
            f"Harga: {harga:.2f}\n"
            f"Support: {sup:.2f}\n"
            f"TP: {tp:.2f}\n"
            f"SL: {sl:.2f}\n\n"
            f"Udah di lantai, jangan FOMO all-in, santai aja! 🚬"
        )
    if near_res:
        tp = harga * 0.96
        sl = harga * 1.01
        return (
            f"SELL 🔻 UDAH DI ATAP!\n"
            f"Harga: {harga:.2f}\n"
            f"Resistance: {res:.2f}\n"
            f"TP: {tp:.2f}\n"
            f"SL: {sl:.2f}\n\n"
            f"Jangan serakah, amankan cuan! 💸"
        )
    return (
        f"WAIT 🟡 SABAR CUY, JANGAN FOMO!\n"
        f"Harga: {harga:.2f}\n"
        f"Support: {sup:.2f} | Res: {res:.2f}\n"
        f"Market lagi di tengah, ngopi dulu aja ☕🚬"
    )

def kirim(pesan):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    data = {"chat_id": CHAT_ID, "text": pesan}
    try:
        requests.post(url, data=data, timeout=10)
    except Exception as e:
        print(e)

def cek():
    for nama, sym in COINS.items():
        try:
            df = yf.download(sym, period="2d", interval="30m", progress=False)
            if df.empty:
                continue
            close = df["Close"]
            high = df["High"]
            low = df["Low"]
            harga = float(close.iloc[-1])
            pesan = sinyal(harga, high, low)
            kirim(f"{nama} ({sym}) - {pesan}")
        except Exception as e:
            print(nama, e)

while True:
    cek()
    time.sleep(1800)
