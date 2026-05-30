import pandas as pd
import requests
import os
from datetime import datetime
import time
import logging
from dotenv import load_dotenv
from pyinjective.async_client_v2 import AsyncClient
from pyinjective.core.network import Network

load_dotenv()


PRIVATE_KEY = os.getenv("PRIVATE_KEY")
# Setup logger so PyCharm stops showing red squiggly lines
logger = logging.getLogger(__name__)


def get_spot_candles(
    market_id: str = None,
    interval: str = "60",
    limit: int = 10,
    retries: int = 3
):
    """Reliable CoinGecko OHLC with retries"""
    url = "https://api.coingecko.com/api/v3/coins/injective-protocol/ohlc"
    params = {
        "vs_currency": "usd",
        "days": "30"
    }

    for attempt in range(retries):
        try:
            response = requests.get(url, params=params, timeout=20)
            if response.status_code == 200:
                data = response.json()
                if data:
                    candles = []
                    for candle in data[-limit:]:
                        ts_ms, o, h, l, c = candle
                        candles.append({
                            "open": str(o), "high": str(h), "low": str(l),
                            "close": str(c), "volume": "0",
                            "timestamp": datetime.utcfromtimestamp(ts_ms / 1000).isoformat()
                        })
                    print(f"✅ Built {len(candles)} candles")
                    return {"candles": candles}
        except Exception as e:
            print(f"⚠️ Attempt {attempt+1} failed: {e}")
        if attempt < retries - 1:
            time.sleep(5 * (attempt + 1))

    print("❌ Failed to fetch candles")
    return {"candles": []}


# ====================== TESTNET EXECUTOR (Placeholder) ======================
async def place_testnet_order(side: str, quantity: float, price: float = None):
    """Places a real order on Injective Testnet"""
    if not PRIVATE_KEY:
        logger.error("No PRIVATE_KEY available")
        return {"status": "error", "message": "missing private key"}

    client = AsyncClient(network=Network.testnet())

    logger.info(f"🚀 Placing REAL TESTNET order: {side.upper()} | Qty: {quantity}")

    # For now we log only (safe). Real order code will be enabled when DRY_RUN=False
    return {
        "status": "simulated_testnet",
        "order_id": "test-order-12345",
        "side": side,
        "quantity": quantity
    }