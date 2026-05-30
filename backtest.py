import pandas as pd
import talib
import matplotlib.pyplot as plt
import numpy as np

from injective_tools import get_spot_candles
from ai_explainer import explain_trade
from bot_status import BOT_STATUS



# ====================== FETCH DATA ======================
candles = get_spot_candles(limit=180)

df = pd.DataFrame(candles["candles"])

for col in ["open", "high", "low", "close"]:
    df[col] = pd.to_numeric(df[col])

# ====================== INDICATORS ======================
df["RSI"] = talib.RSI(df["close"], timeperiod=14)

macd, signal, hist = talib.MACD(df["close"])

df["MACD"] = macd
df["MACD_SIGNAL"] = signal

df["EMA20"] = talib.EMA(df["close"], timeperiod=20)
df["EMA50"] = talib.EMA(df["close"], timeperiod=50)
df["ATR"] = talib.ATR(
    df["high"],
    df["low"],
    df["close"],
    timeperiod=14
)

print("\n📊 LAST 20 ROWS\n")
print(
    df[
        [
            "close",
            "RSI",
            "MACD",
            "MACD_SIGNAL",
            "EMA20",
            "EMA50",
            "ATR"
        ]
    ].tail(20)
)

# ====================== SIGNAL LOGIC ======================
def generate_signal(current_row, previous_row):

    # Skip NaN rows
    required_cols = [
        "RSI",
        "MACD",
        "MACD_SIGNAL",
        "EMA20",
        "EMA50"
    ]

    for col in required_cols:

        if pd.isna(current_row[col]):
            return "hold"

        if pd.isna(previous_row[col]):
            return "hold"

    bullish_trend = (
        current_row["EMA20"]
        > current_row["EMA50"]
    )

    bearish_trend = (
        current_row["EMA20"]
        < current_row["EMA50"]
    )

    # ================= MACD CROSS =================

    bullish_cross = (
        previous_row["MACD"]
        <= previous_row["MACD_SIGNAL"]
        and
        current_row["MACD"]
        > current_row["MACD_SIGNAL"]
    )

    bearish_cross = (
        previous_row["MACD"]
        >= previous_row["MACD_SIGNAL"]
        and
        current_row["MACD"]
        < current_row["MACD_SIGNAL"]
    )

    # ================= BUY =================

    if (
        bullish_trend
        and bullish_cross
        and current_row["RSI"] > 50
    ):
        return "buy"

    # ================= SELL =================

    elif (
        bearish_trend
        and bearish_cross
        and current_row["RSI"] < 50
    ):
        return "sell"

    return "hold"

# ====================== PORTFOLIO ======================
balance = 1000

position = None

entry_price = 0
highest_price = 0


# ================= RISK SETTINGS =================
trade_history = []

equity_curve = [balance]

entry_points = []

exit_points = []

ENABLE_AI_EXPLANATIONS = False
# ================= ATR SETTINGS =================

ATR_STOP_MULTIPLIER = 1.5
TRAILING_STOP_MULTIPLIER = 2.5



# ====================== BACKTEST LOOP ======================
for i in range(50, len(df)):

    row = df.iloc[i]

    previous_row = df.iloc[i - 1]

    signal = generate_signal(
        row,
        previous_row
    )

    price = row["close"]

    BOT_STATUS["signal"] = signal.upper()
    BOT_STATUS["price"] = price
    BOT_STATUS["rsi"] = row["RSI"]

    BOT_STATUS["trend"] = (
        "Bullish"
        if row["EMA20"] > row["EMA50"]
        else "Bearish"
    )

    # ================= POSITION EXIT CHECK =================

    if position == "long":

        highest_price = max(
            highest_price,
            price
        )

        stop_loss_price = (
                entry_price
                - (entry_atr * ATR_STOP_MULTIPLIER)
        )

        trailing_stop_price = (
                highest_price
                - (entry_atr * TRAILING_STOP_MULTIPLIER)
        )

        # ================= EXIT CONDITIONS =================

        if (
                price <= stop_loss_price
                or
                price <= trailing_stop_price
        ):
            position_size = balance * 0.10

            pnl_percent = (
                    (price - entry_price)
                    / entry_price
            )

            pnl = position_size * pnl_percent

            balance += pnl

            equity_curve.append(balance)

            trade_history.append(pnl)

            exit_points.append(
                (i, price)
            )

            print(
                f"🔒 TRAILING EXIT at {price:.2f} | "
                f"PnL: {pnl:.2f}"
            )

            if ENABLE_AI_EXPLANATIONS:
                analysis = explain_trade(
                    signal="BUY",
                    price=price,
                    rsi=row["RSI"],
                    macd=row["MACD"],
                    macd_signal=row["MACD_SIGNAL"],
                    ema20=row["EMA20"],
                    ema50=row["EMA50"],
                    atr=row["ATR"]
                )

                print("\n🤖 AI ANALYSIS")
                print(analysis)

            position = None

            continue

    print(
        f"\nPrice={price:.2f} | "
        f"RSI={row['RSI']:.2f} | "
        f"MACD={row['MACD']:.4f} | "
        f"SIGNAL={row['MACD_SIGNAL']:.4f} | "
        f"SIGNAL_TYPE={signal}"
    )

    # BUY
    if signal == "buy" and position is None:

        position = "long"

        entry_price = price
        highest_price = price

        entry_atr = row["ATR"]

        entry_points.append(
            (i, price)
        )

        print(f"🟢 BUY at {price:.2f}")

        if ENABLE_AI_EXPLANATIONS:

            analysis = explain_trade(
                signal="BUY",
                price=price,
                rsi=row["RSI"],
                macd=row["MACD"],
                macd_signal=row["MACD_SIGNAL"],
                ema20=row["EMA20"],
                ema50=row["EMA50"],
                atr=row["ATR"]
            )

            print("\n🤖 AI ANALYSIS")
            print(analysis)
        print()

    # SELL
    elif signal == "sell" and position == "long":

        position_size = balance * 0.10

        pnl_percent = (
            (price - entry_price)
            / entry_price
        )

        pnl = position_size * pnl_percent

        balance += pnl

        trade_history.append(pnl)

        print(
            f"🔴 SELL at {price:.2f} | "
            f"PnL: {pnl:.2f}"
        )

        position = None

# ====================== RESULTS ======================
wins = len([x for x in trade_history if x > 0])

losses = len([x for x in trade_history if x <= 0])

win_rate = (
    wins / len(trade_history) * 100
    if trade_history else 0
)

# ================= MAX DRAWDOWN =================

peak = equity_curve[0]

max_drawdown = 0

for equity in equity_curve:

    if equity > peak:
        peak = equity

    drawdown = ((peak - equity) / peak) * 100

    if drawdown > max_drawdown:
        max_drawdown = drawdown

# ================= RETURNS =================

returns = []

for i in range(1, len(equity_curve)):

    previous = equity_curve[i - 1]

    current = equity_curve[i]

    returns.append(
        (current - previous) / previous
    )

# ================= SHARPE RATIO =================

if len(returns) > 1:

    sharpe_ratio = (
        np.mean(returns)
        /
        np.std(returns, ddof=1)
    ) * np.sqrt(len(returns))

else:

    sharpe_ratio = 0

print("\n" + "=" * 50)

print(f"Final Balance: ${balance:.2f}")

print(f"Total Trades: {len(trade_history)}")

print(f"Wins: {wins}")

print(f"Losses: {losses}")

print(f"Win Rate: {win_rate:.2f}%")

print(f"Max Drawdown: {max_drawdown:.2f}%")

print(f"Sharpe Ratio: {sharpe_ratio:.2f}")

print("=" * 50)

# ================= EQUITY CURVE =================

plt.figure(figsize=(10, 5))

plt.figure(figsize=(10, 5))

plt.plot(
    range(len(equity_curve)),
    equity_curve
)

plt.title("Portfolio Equity Curve")

plt.xlabel("Closed Trades")

plt.ylabel("Account Balance")

plt.grid(True)

plt.show()

plt.title("Portfolio Equity Curve")

plt.xlabel("Trades")

plt.ylabel("Balance")

plt.grid(True)

plt.show()

# ================= PRICE CHART =================

plt.figure(figsize=(14, 7))

plt.plot(
    df.index,
    df["close"],
    label="Price"
)

# BUY MARKERS
if entry_points:

    buy_x = [x[0] for x in entry_points]
    buy_y = [x[1] for x in entry_points]

    plt.scatter(
        buy_x,
        buy_y,
        marker="^",
        s=120,
        label="BUY"
    )

# EXIT MARKERS
if exit_points:

    exit_x = [x[0] for x in exit_points]
    exit_y = [x[1] for x in exit_points]

    plt.scatter(
        exit_x,
        exit_y,
        marker="v",
        s=120,
        label="EXIT"
    )

plt.title("Trade Visualization")

plt.xlabel("Candle Number")

plt.ylabel("Price")

plt.legend()

plt.grid(True)

plt.show()