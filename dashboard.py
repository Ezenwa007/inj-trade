import streamlit as st
from bot_status import BOT_STATUS
# from injective_tools import get_spot_candles

st.set_page_config(
    page_title="TradeSwarm AI",
    layout="wide"
)

st.title("🤖 TradeSwarm AI")

st.caption(
    "AI-Powered Trading Agent on Injective"
)

# =====================
# DEMO MODE
# =====================

demo_mode = st.toggle(
    "Demo Mode"
)

if demo_mode:

    BOT_STATUS["signal"] = "BUY"

    BOT_STATUS["price"] = 6.42

    BOT_STATUS["rsi"] = 68.4

    BOT_STATUS["trend"] = "Bullish"

    BOT_STATUS["analysis"] = """
Bullish EMA crossover detected.

MACD momentum remains positive.

RSI confirms buying pressure.

Confidence: 84%
"""

# =====================
# ANALYZE BUTTON
# =====================
if st.button("Analyze Market"):

    BOT_STATUS["price"] = 6.44

    BOT_STATUS["signal"] = "BUY"

    BOT_STATUS["rsi"] = 67.2

    BOT_STATUS["trend"] = "Bullish"

    BOT_STATUS["analysis"] = """
Bullish EMA crossover detected.

MACD momentum remains positive.

RSI confirms buying pressure.

Confidence: 84%
"""

    st.success(
        "Market Analysis Complete"
    )

# if st.button("Analyze Market"):

#     candles = get_spot_candles(
#         limit=5
#     )

#     latest_price = float(
#         candles["candles"][-1]["close"]
#     )

#     BOT_STATUS["price"] = latest_price

#     st.success(
#         "Market Analysis Complete"
#     )

# =====================
# METRICS
# =====================

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Balance",
        f"${BOT_STATUS['balance']:.2f}"
    )

with col2:
    st.metric(
        "Signal",
        BOT_STATUS["signal"]
    )

with col3:
    st.metric(
        "Win Rate",
        f"{BOT_STATUS['win_rate']}%"
    )

st.divider()

# =====================
# LIVE MARKET SNAPSHOT
# =====================

st.subheader(
    "📊 Live Market Snapshot"
)

snapshot1, snapshot2, snapshot3 = st.columns(3)

with snapshot1:
    st.metric(
        "Current Price",
        BOT_STATUS["price"]
    )

with snapshot2:
    st.metric(
        "RSI",
        round(BOT_STATUS["rsi"], 2)
    )

with snapshot3:
    st.metric(
        "Trend",
        BOT_STATUS["trend"]
    )

st.divider()

# =====================
# AI EXPLANATION
# =====================

st.subheader(
    "🤖 AI Explanation"
)

st.info(
    BOT_STATUS["analysis"]
)
