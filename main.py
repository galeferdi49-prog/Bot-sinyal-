import yfinance as yf
import requests
import time
import pandas as pd

TOKEN = "8412348160:AAG8iX2T2M6V8Jf8D6bR2x7X1Y4qZ9pL0m"
CHAT_ID = "7913493201"

def kirim_telegram(pesan):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    data = {"chat_id": CHAT_ID, "text": pesan}
    try:
        requests.post(url, data=data, timeout=10)
    except Exception as e:
        print("Gagal kirim:", e)

def ambil_data(simbol):
    try:
        df = yf.download(simbol, period="3d", interval="1h", progress=False, auto_adjust=True)
        if df.empty:
            return None
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        return df
    except Exception as e:
        print(f"Gagal ambil {simbol}:", e)
        return None

def hitung_sr(df):
    try:
        # Support = Low terendah 50 candle terakhir
        # Resistance = High tertinggi 50 candle terakhir
        support = df['Low'].tail(50).min()
        resistance = df['High'].tail(50).max()
        return float(support), float(resistance)
    except:
        return None, None

def cek():
    coins = [
        ("BTC-USD", "BTC"),
        ("ETH-USD", "ETH"),
        ("SOL-USD", "SOL"),
        ("GC=F", "XAUUSD"),  # Emas
    ]

    for simbol, nama in coins:
        df = ambil_data(simbol)
        if df is None:
            continue

        harga = float(df['Close'].iloc[-1])
        support, resistance = hitung_sr(df)
        if support is None:
            continue

        # Cek jarak ke Support / Resistance (toleransi 0.5%)
        jarak_support = abs(harga - support) / support * 100
        jarak_resistance = abs(harga - resistance) / resistance * 100

        sinyal_ = None
        if jarak_support <= 0.5:
            sinyal_ = "BUY"
        elif jarak_resistance <= 0.5:
            sinyal_ = "SELL"

        if sinyal_:
            # TP / SL beda Crypto vs Emas
            if nama == "XAUUSD":
                if sinyal_ == "BUY":
                    tp = harga * 1.01   # TP +1%
                    sl = harga * 0.995 # SL -0.5%
                else:
                    tp = harga * 0.99   # TP -1%
                    sl = harga * 1.005 # SL +0.5%
            else:
                if sinyal_ == "BUY":
                    tp = harga * 1.03
                    sl = harga * 0.98
                else:
                    tp = harga * 0.97
                    sl = harga * 1.02

            emoji = "🟢" if sinyal_ == "BUY" else "🔴"
            pesan = (
                f"{emoji} SINYAL {sinyal_} {nama}\n"
                f"Harga: {harga:.2f}\n"
                f"Support: {support:.2f}\n"
                f"Resistance: {resistance:.2f}\n"
                f"TP: {tp:.2f}\n"
                f"SL: {sl:.2f}"
            )
            print(pesan)
            kirim_telegram(pesan)

        time.sleep(2)

# Loop utama, cek tiap 5 menit
while True:
    try:
        cek()
    except Exception as e:
        print("Error di cek():", e)
    time.sleep(300)
