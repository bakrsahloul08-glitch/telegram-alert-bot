import requests
import time
import os

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

TOKEN_ADDRESS = "So11111111111111111111111111111111111111112"  # CHANGE THIS
CHECK_INTERVAL = 600  # 10 minutes

last_price = None
last_volume = None

def send(msg):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, json={"chat_id": CHAT_ID, "text": msg})

def fetch():
    url = f"https://api.dexscreener.com/latest/dex/tokens/{TOKEN_ADDRESS}"
    data = requests.get(url).json()
    pair = data["pairs"][0]

    price = float(pair["priceUsd"])
    volume = float(pair["volume"]["h24"])
    liquidity = float(pair["liquidity"]["usd"])
    mcap = float(pair.get("fdv", 0))

    return price, volume, liquidity, mcap

send("🤖 Bot started. Market update every 10 minutes.")

while True:
    try:
        price, volume, liquidity, mcap = fetch()

        message = (
            f"📊 Token Update\n"
            f"💰 Price: ${price:.6f}\n"
            f"🔊 24h Volume: ${volume:,.0f}\n"
            f"💧 Liquidity: ${liquidity:,.0f}\n"
            f"🏷 Market Cap: ${mcap:,.0f}\n"
        )

        # ---- Pump Detection Logic ----
        if last_price and last_volume:
            price_up = price > last_price * 1.03      # +3%
            volume_up = volume > last_volume * 1.5    # +50%
            safe_liquidity = liquidity > 20_000

            if price_up and volume_up and safe_liquidity:
                message += "\n🚀 POSSIBLE PUMP SIGNAL\n📈 Price + Volume rising"

        send(message)

        last_price = price
        last_volume = volume

    except Exception as e:
        send(f"⚠️ Error: {e}")

    time.sleep(CHECK_INTERVAL)
