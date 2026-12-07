import os
import yfinance as yf
import requests

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

def kirim_telegram(pesan):
    if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        print("Token / Chat ID belum di-set")
        return
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    data = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": pesan,
        "parse_mode": "Markdown"
    }
    r = requests.post(url, data=data, timeout=20)
    print("Telegram:", r.status_code)

def sinyal(high, low, close, harga):
    lookback = 30
    sup = low.iloc[-lookback:].min()
    res = high.iloc[-lookback:].max()

    if abs(harga - sup) / sup < 0.02:
        return "BUY", sup, res
    elif abs(harga - res) / res < 0.02:
        return "SELL", sup, res
    else:
        return None

def ambil_harga(symbol):
    try:
        df = yf.download(symbol, period="1d", interval="1m", progress=False)
        if df.empty:
            return None
        # Fix yfinance baru yang kolomnya jadi MultiIndex
        df.columns = [c[0] if isinstance(c, tuple) else c for c in df.columns]
        return float(df["Close"].iloc[-1])
    except Exception as e:
        print(symbol, "ambil_harga error:", e)
        return None

def cek():
    coins = [
        ("BTC-USD", "BTC"),
        ("ETH-USD", "ETH"),
        ("SOL-USD", "SOL"),
    ]

    for symbol, nama in coins:
        try:
            df = yf.download(symbol, period="3mo", interval="1d", progress=False)
            if df.empty:
                continue

            # Fix yfinance baru yang kolomnya jadi MultiIndex
            df.columns = [c[0] if isinstance(c, tuple) else c for c in df.columns]

            harga = float(df["Close"].iloc[-1])
            high = df["High"]
            low = df["Low"]
            close = df["Close"]

            result = sinyal(high, low, close, harga)
            if result is None:
                print(nama, "tidak ada sinyal, harga:", harga)
                continue

            sinyal_, support, resist = result

            if sinyal_ == "BUY":
                tp = harga * 1.03
                sl = harga * 0.98
            else:
                tp = harga * 0.97
                sl = harga * 1.02

            pesan = f"🚨 *SINYAL {sinyal_} {symbol}*\n"
            pesan += f"Harga: ${harga:,.2f}\n"
            pesan += f"Support: ${support:,.2f} | Resist: ${resist:,.2f}\n"
            pesan += f"TP: ${tp:,.2f} | SL: ${sl:,.2f}\n"

            print(pesan)
            kirim_telegram(pesan)

        except Exception as e:
            print(nama, e)

cek()
