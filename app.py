import os
import time
import json
import csv
import pandas as pd
import talib
import asyncio
import logging
from datetime import datetime
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage

from injective_tools import get_spot_candles, place_testnet_order

load_dotenv()

logger = logging.getLogger(__name__)
PRIVATE_KEY = os.getenv("PRIVATE_KEY")
if not PRIVATE_KEY:
    logger.error("❌ PRIVATE_KEY not found in .env!")
    exit(1)

# ====================== LOGGING ======================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    handlers=[logging.FileHandler("trading_bot.log", encoding="utf-8"), logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

# ====================== CONFIG ======================
DRY_RUN = True
# ====================== PORTFOLIO STATE ======================
current_position = {
    "side": None,
    "entry_price": 0,
    "size": 0
}
# ====================== RISK SETTINGS ======================
STOP_LOSS_PERCENT = 2
TAKE_PROFIT_PERCENT = 4
MAX_POSITION_SIZE = 0.10
# ← Change to False when you want REAL trades
PRIVATE_KEY = os.getenv("PRIVATE_KEY")

if not PRIVATE_KEY:
    logger.error("❌ PRIVATE_KEY not found in .env file!")
    exit(1)

# ====================== LLM (OpenRouter) ======================
load_dotenv()   # make sure this line is here

openrouter_key = os.getenv("OPENROUTER_API_KEY")
if not openrouter_key:
    raise ValueError("❌ OPENROUTER_API_KEY not found in .env file!")

# This line is critical for langchain-openai to work with OpenRouter
os.environ["OPENAI_API_KEY"] = openrouter_key

llm = ChatOpenAI(
    model="openrouter/free",
    temperature=0.0,
    base_url="https://openrouter.ai/api/v1",
)
# ====================== CHART ANALYST ======================
def analyze_chart(candles_dict: dict):
    df = pd.DataFrame(candles_dict["candles"])
    for col in ["open", "high", "low", "close", "volume"]:
        df[col] = pd.to_numeric(df[col])

    df['RSI'] = talib.RSI(df['close'], timeperiod=14)
    df['EMA_20'] = talib.EMA(df['close'], timeperiod=20)
    df['EMA_50'] = talib.EMA(df['close'], timeperiod=50)

    macd, signal, hist = talib.MACD(df['close'])
    df['MACD'] = macd
    df['MACD_SIGNAL'] = signal

    upper, middle, lower = talib.BBANDS(df['close'])
    df['BB_UPPER'] = upper
    df['BB_LOWER'] = lower

    if df.empty:
        raise ValueError("DataFrame is empty")

    latest = df.iloc[-1]
    return {
        "rsi": float(latest["RSI"]) if pd.notna(latest["RSI"]) else 0,
        "price": float(latest["close"]) if pd.notna(latest["close"]) else 0,
        "ema20": float(latest["EMA_20"]) if pd.notna(latest["EMA_20"]) else 0,
        "ema50": float(latest["EMA_50"]) if pd.notna(latest["EMA_50"]) else 0,
        "macd": float(latest["MACD"]) if pd.notna(latest["MACD"]) else 0,
        "macd_signal": float(latest["MACD_SIGNAL"]) if pd.notna(latest["MACD_SIGNAL"]) else 0,
        "bb_upper": float(latest["BB_UPPER"]) if pd.notna(latest["BB_UPPER"]) else 0,
        "bb_lower": float(latest["BB_LOWER"]) if pd.notna(latest["BB_LOWER"]) else 0,
    }



# ====================== DECISION AGENT ======================
def make_decision():
    candles = get_spot_candles(limit=100)
    tech = analyze_chart(candles)

    context = f"""
Current INJ/USDT Market Data:
- Price: ${tech['price']:.2f}
- RSI (14): {tech['rsi']:.1f}
- EMA20: {tech['ema20']:.2f} | EMA50: {tech['ema50']:.2f}
- MACD: {tech['macd']:.4f} | Signal: {tech['macd_signal']:.4f}
- Bollinger Bands: Lower {tech['bb_lower']:.2f} | Upper {tech['bb_upper']:.2f}
"""

    prompt = f"""{context}

You are an expert Injective trader. Based ONLY on the technical data above, decide the best immediate action.

Respond with **ONLY** valid JSON and nothing else.

{{
  "action": "buy" | "sell" | "hold",
  "confidence": <integer 0-100>,
  "reason": "one short clear sentence",
  "size": <float 0.0-1.0>
}}
"""

    response = llm.invoke([HumanMessage(content=prompt)])
    raw = response.content.strip()

    print("🔍 Raw LLM response:", repr(raw[:500]))

    try:
        decision = json.loads(raw)
    except:
        import re
        match = re.search(r'\{.*\}', raw, re.DOTALL)
        decision = json.loads(match.group(0)) if match else None

    if not decision or "action" not in decision:
        decision = {
            "action": "hold",
            "confidence": 40,
            "reason": "LLM did not return valid JSON",
            "size": 0.0
        }

    decision["price"] = tech["price"]

    return decision

# ====================== TRADE LOGGER ======================
def log_trade(decision, result):

    with open("trade_history.csv", "a", newline="") as file:

        writer = csv.writer(file)

        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            decision.get("action"),
            decision.get("confidence"),
            decision.get("size"),
            decision.get("reason"),
            result
        ])
# ====================== RISK CHECKER ======================
def check_risk(price):

    global current_position

    if current_position["side"] != "long":
        return None

    entry = current_position["entry_price"]

    if entry == 0:
        return None

    pnl_percent = ((price - entry) / entry) * 100

    # Stop loss
    if pnl_percent <= -STOP_LOSS_PERCENT:
        logger.warning("🛑 STOP LOSS TRIGGERED")

        return {
            "action": "sell",
            "confidence": 100,
            "reason": "Stop loss triggered",
            "size": current_position["size"]
        }

    # Take profit
    if pnl_percent >= TAKE_PROFIT_PERCENT:
        logger.info("💰 TAKE PROFIT TRIGGERED")

        return {
            "action": "sell",
            "confidence": 100,
            "reason": "Take profit triggered",
            "size": current_position["size"]
        }

    return None

# ====================== EXECUTOR ======================
async def execute_trade(decision: dict):
    if decision.get("action") == "hold" or decision.get("size", 0) <= 0:
        logger.info("✅ No trade needed (hold or zero size)")
        return

    action = decision["action"]
    global current_position
    size = float(decision.get("size", 0.0))

    logger.info(f"{'🟢 LIVE TESTNET' if not DRY_RUN else '🧪 DRY-RUN'} → {action.upper()} | Size: {size}")

    if DRY_RUN:
        logger.info("   → DRY RUN MODE: Order NOT sent")
        return

    # Real execution on testnet
    try:
        result = await place_testnet_order(side=action, quantity=size)
        logger.info(f"✅ Testnet order placed: {result}")
        log_trade(decision, result)
        # Update portfolio state
        if action == "buy":
            current_position = {
                "side": "long",
                "entry_price": decision.get("price", 0),
                "size": size
            }

        elif action == "sell":
            current_position = {
                "side": None,
                "entry_price": 0,
                "size": 0
            }

        logger.info(f"📦 Updated Position: {current_position}")
    except Exception as e:
        logger.error(f"❌ Order execution failed: {e}")

# ====================== TRADING LOOP ======================
def run_trading_loop(interval_seconds: int = 600):

    logger.info("🚀 Starting Trading Bot")

    try:
        while True:

            print("\n" + "=" * 80)
            print("🔄 NEW TRADING CYCLE")
            print("=" * 80)

            # STEP 1
            print("📡 Fetching candles...")
            candles = get_spot_candles(limit=100)

            print("Candles received:")
            print(candles)

            # STEP 2
            print("📊 Running technical analysis...")
            tech = analyze_chart(candles)

            print("Technical indicators:")
            print(tech)

            # STEP 3
            print("🤖 Getting AI decision...")
            decision = make_decision()
            # Check stop loss / take profit
            risk_decision = check_risk(
                price=decision.get("price", 0)
            )

            if risk_decision:
                decision = risk_decision

            print("Decision:")
            print(decision)

            # STEP 4
            print("⚡ Executing trade...")
            asyncio.run(execute_trade(decision))

            print("✅ Cycle complete")

            print("-" * 80)

            time.sleep(interval_seconds)

    except Exception as e:
        import traceback

        print("\n❌ FULL ERROR:")
        traceback.print_exc()

        logger.error(f"Bot crashed: {e}")


if __name__ == "__main__":
    run_trading_loop(interval_seconds=600)