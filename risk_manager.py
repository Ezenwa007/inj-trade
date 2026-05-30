MAX_RISK_PER_TRADE = 0.02
MAX_OPEN_TRADES = 3
STOP_LOSS = 0.015
TAKE_PROFIT = 0.04

def validate_trade(balance, position_size):

    risk = position_size / balance

    if risk > MAX_RISK_PER_TRADE:
        return False

    return True