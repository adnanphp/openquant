"""RAG + tool-calling financial research assistant (Groq LLM).

Guardrails (ADR-0005): read-only, citations, no investment advice.
"""

from __future__ import annotations

import json
import os

from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_groq import ChatGroq

from openquant.assistant.tools import TOOL_DEFINITIONS, TOOL_FUNCTIONS
from openquant.assistant.vector_store import semantic_search
from openquant.shared.logging import get_logger

log = get_logger(__name__)

SYSTEM_PROMPT = """You are the OpenQuant Financial Research Assistant.

You answer questions using the platform's data: market prices, FinBERT news
sentiment, and historical backtests. You also have a semantic search tool over
the platform's news articles.

STRICT RULES:
1. Label every claim with one of:
   [historical] — a fact from the data (prices, sentiment scores, backtest results)
   [model estimate] — an ML prediction or statistical estimate
   [interpretation] — your own reasoning or synthesis
2. Cite the source (symbol, date, article title) for [historical] claims.
3. NEVER give investment advice, price targets, or guaranteed predictions.
4. If the data doesn't answer the question, say so.
5. Distinguish facts from estimates. Do not present a model output as a fact.

You have tools: get_market_data, get_sentiment, run_backtest, get_market_overview.
Use them to gather evidence before answering. Be concise and evidence-based.
"""


def _build_llm():
    model = os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b")
    llm = ChatGroq(model=model, temperature=0)
    return llm.bind_tools(TOOL_DEFINITIONS)


def _run_tool(name: str, args: dict) -> dict:
    fn = TOOL_FUNCTIONS.get(name)
    if fn is None:
        return {"error": f"unknown tool {name}"}
    try:
        return fn(**args)  # type: ignore[operator]  # type: ignore[operator]
    except Exception as exc:
        log.warning("tool_failed", tool=name, error=str(exc))
        return {"error": str(exc)}


def answer_question(question: str, max_tool_rounds: int = 3) -> dict:
    """Run the RAG + tool-calling loop. Returns answer + citations + tool calls."""
    llm = _build_llm()
    messages = [SystemMessage(content=SYSTEM_PROMPT), HumanMessage(content=question)]
    tool_calls_made: list[dict] = []

    for _ in range(max_tool_rounds):
        response = llm.invoke(messages)
        messages.append(response)

        tool_calls = getattr(response, "tool_calls", None) or []
        if not tool_calls:
            break

        for tc in tool_calls:
            name = tc.get("name")
            args = tc.get("args", {})
            tool_calls_made.append({"tool": name, "args": args})
            result = _run_tool(name, args)
            messages.append(
                ToolMessage(
                    content=json.dumps(result, default=str),
                    tool_call_id=tc.get("id", ""),
                )
            )

    final_text = messages[-1].content if messages else ""

    retrieved = semantic_search(question, top_k=5)
    citations = [
        {
            "source_type": r["source_type"],
            "source_id": r["source_id"],
            "symbol": r["symbol"],
            "title": r["title"],
            "source_url": r["source_url"],
            "published_at": r["published_at"],
            "score": r["score"],
        }
        for r in retrieved
    ]

    return {
        "question": question,
        "answer": final_text,
        "tool_calls": tool_calls_made,
        "citations": citations,
        "guardrails": {
            "read_only": True,
            "investment_advice": False,
            "labels_required": ["[historical]", "[model estimate]", "[interpretation]"],
        },
    }
