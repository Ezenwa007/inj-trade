import requests
import os


OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")


def explain_trade(
    signal,
    price,
    rsi,
    macd,
    macd_signal,
    ema20,
    ema50,
    atr
):

    prompt = f"""
Signal: {signal}

Price: {price}

RSI: {rsi}

MACD: {macd}

MACD Signal: {macd_signal}

EMA20: {ema20}

EMA50: {ema50}

ATR: {atr}

Explain:
- Why the signal occurred
- Strengths
- Risks
- Confidence score

Keep under 100 words.
"""

    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": "deepseek/deepseek-chat-v3-0324:free",
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        }
    )

    return response.json()["choices"][0]["message"]["content"]