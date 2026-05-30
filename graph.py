from langgraph.graph import StateGraph, START, END
from typing import TypedDict

class TradeState(TypedDict):
    market: str
    research_data: dict
    technical_analysis: dict
    decision: dict
    executed: bool
    balance: float
    open_positions: list
    risk_score: float

def researcher_node(state: TradeState):
    return {
        "research_data": {
            "market_sentiment": "bullish",
            "news": []
        }
    }


def analyst_node(state: TradeState):

    ta = state["technical_analysis"]

    if ta["rsi"] < 30:
        signal = "buy"

    elif ta["rsi"] > 70:
        signal = "sell"

    else:
        signal = "hold"

    return {
        "decision": {
            "signal": signal,
            "confidence": ta["confidence"]
        }
    }


def executor_node(state: TradeState):
    return {
        "executed": True
    }


def should_execute(state: TradeState):
    confidence = state["technical_analysis"]["confidence"]

    if confidence >= 7:
        return "execute"

    return END

graph = StateGraph(TradeState)

graph.add_node("research", researcher_node)
graph.add_node("analyze", analyst_node)
graph.add_node("execute", executor_node)

graph.add_edge(START, "research")
graph.add_edge("research", "analyze")
graph.add_conditional_edges("analyze", should_execute)  # low-risk check
graph.add_edge("execute", END)

workflow = graph.compile()  # persistence