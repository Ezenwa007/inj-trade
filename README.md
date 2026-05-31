# 🤖 TradeSwarm AI

AI-Powered Autonomous Trading Intelligence for the Injective Ecosystem

## Overview

TradeSwarm AI is an intelligent trading assistant built on Injective that combines quantitative market analysis, risk management and AI-generated trade explanations.

Instead of simply generating buy and sell signals, TradeSwarm AI explains *why* a trade is being recommended, helping traders make informed decisions with transparency and confidence.

The platform analyzes real-time market data, evaluates technical indicators, manages risk dynamically and presents insights through an interactive dashboard.

---

## Problem

Crypto traders face three major challenges:

- Information overload from multiple indicators
- Lack of transparency behind trading signals
- Poor risk management leading to unnecessary losses

Most trading bots operate as black boxes, making it difficult for users to understand why decisions are being made.

---

## Solution

TradeSwarm AI combines:

- Quantitative trading strategies
- AI-powered trade explanations
- Dynamic risk management
- Performance analytics
- Interactive dashboards

This creates a transparent and intelligent trading assistant rather than just another signal generator.

---

## Key Features

### 📊 Market Analysis

TradeSwarm AI analyzes live market data using:

- RSI (Relative Strength Index)
- MACD
- EMA Crossovers
- ATR Volatility Analysis

---

### 🤖 AI Trade Explanations

For every signal, the system generates a natural language explanation.

Example:

> BUY Signal Detected
>
> EMA20 remains above EMA50, indicating a bullish trend.
> MACD momentum is positive and RSI confirms buying pressure.
>
> Confidence: 84%

---

### 🛡 Risk Management

Built-in protection mechanisms include:

- ATR-Based Stop Loss
- ATR-Based Take Profit
- Dynamic Trailing Stops

These help lock in profits while minimizing downside risk.

---

### 📈 Backtesting Engine

The strategy can be tested against historical market data to evaluate:

- Profitability
- Win Rate
- Drawdown
- Risk-adjusted performance

---

### 📉 Performance Analytics

TradeSwarm AI tracks:

- Final Balance
- Total Trades
- Win Rate
- Maximum Drawdown
- Sharpe Ratio

---

### 🖥 Interactive Dashboard

Users can monitor:

- Current Market Signal
- Live Market Snapshot
- Trade Analytics
- AI Explanations
- Account Performance

---

## Technology Stack

### Backend

- Python
- Injective SDK
- Pandas
- NumPy
- TA-Lib

### AI Layer

- OpenRouter
- DeepSeek
- LangChain

### Frontend

- Streamlit

### Deployment

- Railway
- Streamlit Cloud

---

## Project Architecture

```text
                    ┌──────────────┐
                    │ Injective API │
                    └──────┬───────┘
                           │
                           ▼
                ┌──────────────────┐
                │ Market Data Layer │
                └────────┬─────────┘
                         │
                         ▼
                ┌──────────────────┐
                │ Indicator Engine │
                │ RSI / MACD / EMA │
                └────────┬─────────┘
                         │
                         ▼
                ┌──────────────────┐
                │ Signal Generator │
                └────────┬─────────┘
                         │
         ┌───────────────┴───────────────┐
         ▼                               ▼
┌─────────────────┐            ┌─────────────────┐
│ Risk Management │            │ AI Explanation  │
│ ATR + Trailing  │            │ OpenRouter LLM  │
└────────┬────────┘            └────────┬────────┘
         │                               │
         └───────────────┬───────────────┘
                         ▼
               ┌───────────────────┐
               │ Streamlit UI      │
               └───────────────────┘
```

---

## Installation

### Clone Repository

```bash
git clone https://github.com/yourusername/tradeswarm-ai.git

cd tradeswarm-ai
```

### Create Virtual Environment

```bash
python -m venv venv
```

### Activate Environment

Windows:

```bash
venv\Scripts\activate
```

Linux/Mac:

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Environment Variables

Create a `.env` file:

```env
OPENROUTER_API_KEY=your_api_key

PRIVATE_KEY=your_private_key
```

---

## Running the Dashboard

```bash
streamlit run dashboard.py
```

---

## Running Backtests

```bash
python backtest.py
```

---

## Example Metrics

```text
Final Balance: $1019.15

Total Trades: 5

Win Rate: 60%

Max Drawdown: 1.42%

Sharpe Ratio: 0.33
```

---

## Future Roadmap

- Multi-Timeframe Analysis
- Portfolio Management
- Telegram Alerts
- Reinforcement Learning Agents
- Automated Trade Execution
- Social Trading Features
- Mobile Application

---

## Why TradeSwarm AI?

TradeSwarm AI is not just another trading bot.

It combines:

✅ Quantitative Trading

✅ Explainable AI

✅ Dynamic Risk Management

✅ Real-Time Market Intelligence

✅ User-Friendly Dashboard

The result is a transparent trading assistant that helps users understand market opportunities rather than blindly following signals.

---

## Team

Built for Hackathon Submission 2026

TradeSwarm AI — Intelligent Trading Through Explainable AI.