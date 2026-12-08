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
    try:
        r = requests.post(url, data=data, timeout=20)
        print("Telegram:", r.status_code, r.text[:200])
    except Exception as e:
        print("Telegram error:", e)

def sinyal(high, low, close, harga):
    # Pakai 20 candle H1 terakhir buat cari SnR terdekat
    lows = low.iloc[-20:]
    highs = high.iloc[-20:]

    sup = float(lows.min())
    res = float(highs.max())

    # Toleransi 1.5%
    jarak_sup = abs(harga - sup) / sup
    jarak_res = abs(harga - res) / res

    print(f"  Support: {sup:.2f} (jarak {jarak_sup*100:.2f}%) | Resist: {res:.2f} (jarak {jarak_res*100:.2f}%)")

    # Cek candle terakhir buat konfirmasi mantul
    candle_terakhir_naik = close.iloc[-1] > close.iloc[-2]
    candle_terakhir_turun = close.iloc[-1] < close.iloc[-2]

    if jarak_sup < 0.015 and candle_terakhir_naik:
        return "BUY", sup, res
    elif jarak_res < 0.015 and candle_terakhir_turun:
        return "SELL", sup, res
    else:
        return None

def cek():
    coins = [
        ("BTC-USD", "BTC"),
        ("ETH-USD", "ETH"),
        ("SOL-USD", "SOL"),
    ]

    ada_sinyal = False

    for symbol, nama in coins:
        try:
            # H1 5 hari biar mirip apk
            df = yf.download(symbol, period="5d", interval="1h", progress=False)
            if df.empty:
                print(nama, "data kosong")
                continue

            # Fix yfinance baru yang kolomnya jadi MultiIndex
            df.columns = [c[0] if isinstance(c, tuple) else c for c in df.columns]

            harga = float(df["Close"].iloc[-1])
            high = df["High"]
            low = df["Low"]
            close = df["Close"]

            print(f"{nama} harga: {harga:.2f}")
            result = sinyal(high, low, close, harga)

            if result is None:
                print(nama, "tidak ada sinyal, harga:", harga)
                continue

            ada_sinyal = True
            sinyal_, support, resist = result

            if sinyal_ == "BUY":
                tp = harga * 1.03
                sl = harga * 0.98
                emoji = "🟢"
            else:
                tp = harga * 0.97
                sl = harga * 1.02
                emoji = "🔴"

            pesan = f"{emoji} *SINYAL {sinyal_} {nama}*\n"
            pesan += f"Harga: ${harga:,.2f}\n"
            pesan += f"Support: ${support:,.2f} | Resist: ${resist:,.2f}\n"
            pesan += f"TP: ${tp:,.2f} | SL: ${sl:,.2f}\n"
            pesan += f"Timeframe: H1 | Strategi: SnR + Candle"

            print(pesan)
            kirim_telegram(pesan)

        except Exception as e:
            print(nama, "error:", e)

    # Biar lu tau botnya jalan & telegram nyambung, kirim heartbeat kalo gak ada sinyal
    # Kalo lu gak mau spam, hapus 2 baris di bawah ini
    if not ada_sinyal:
        kirim_telegram("✅ Bot jalan, cek selesai. Belum ada sinyal SnR (H1) untuk BTC/ETH/SOL.")

cek()
