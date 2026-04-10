"""
search_graph.py
LangGraph pipeline for the AI Document Search Engine powered by PageIndex.ai.

Graph topology
--------------

  [START]
     │
     ▼
  validate_query
     │
     ├─(empty query)──► format_error ──► [END]
     │
     ▼
  retrieve_answer         ← calls PageIndexClient.chat_completions()
     │
     ├─(api error)───► format_error ──► [END]
     │
     ▼
  format_result           ← structures final output for Streamlit
     │
     ▼
  [END]
"""

from __future__ import annotations

from typing import TypedDict, Optional
from langgraph.graph import StateGraph, END
from langgraph.graph.state import CompiledStateGraph

from pageindex import PageIndexClient


# ── State schema ──────────────────────────────────────────────────────────────

class SearchState(TypedDict, total=False):
    query: str
    doc_ids: Optional[list[str]]       # restrict search to specific doc(s)
    chat_history: list[dict]           # full conversation history for multi-turn
    answer: str                        # final answer from PageIndex
    error: Optional[str]
    status: str                        # "ok" | "error"


# ── Graph factory ─────────────────────────────────────────────────────────────

def make_graph(pi_client: PageIndexClient) -> CompiledStateGraph:

    # ── nodes ─────────────────────────────────────────────────────────────────

    def validate_query(state: SearchState) -> SearchState:
        q = (state.get("query") or "").strip()
        if not q:
            return {**state, "status": "error", "error": "Query cannot be empty."}
        return {**state, "query": q, "status": "ok"}

    def retrieve_answer(state: SearchState) -> SearchState:
        history: list[dict] = state.get("chat_history") or []
        messages = history + [{"role": "user", "content": state["query"]}]
        doc_ids: Optional[list[str]] = state.get("doc_ids")

        try:
            kwargs: dict = dict(messages=messages, enable_citations=True)
            if doc_ids:
                kwargs["doc_id"] = doc_ids if len(doc_ids) > 1 else doc_ids[0]

            response = pi_client.chat_completions(**kwargs)
            answer = response["choices"][0]["message"]["content"]
            return {**state, "answer": answer, "status": "ok"}

        except Exception as e:
            return {**state, "status": "error", "error": str(e)}

    def format_result(state: SearchState) -> SearchState:
        return {**state, "status": "ok"}

    def format_error(state: SearchState) -> SearchState:
        return {**state, "answer": "", "status": "error"}

    # ── routing ───────────────────────────────────────────────────────────────

    def after_validate(state: SearchState) -> str:
        return "retrieve_answer" if state["status"] == "ok" else "format_error"

    def after_retrieve(state: SearchState) -> str:
        return "format_result" if state["status"] == "ok" else "format_error"

    # ── graph assembly ────────────────────────────────────────────────────────

    g = StateGraph(SearchState)

    g.add_node("validate_query", validate_query)
    g.add_node("retrieve_answer", retrieve_answer)
    g.add_node("format_result",  format_result)
    g.add_node("format_error",   format_error)

    g.set_entry_point("validate_query")

    g.add_conditional_edges("validate_query", after_validate, {
        "retrieve_answer": "retrieve_answer",
        "format_error":    "format_error",
    })
    g.add_conditional_edges("retrieve_answer", after_retrieve, {
        "format_result": "format_result",
        "format_error":  "format_error",
    })

    g.add_edge("format_result", END)
    g.add_edge("format_error",  END)

    return g.compile()


def run_search(
    graph: CompiledStateGraph,
    query: str,
    doc_ids: Optional[list[str]] = None,
    chat_history: Optional[list[dict]] = None,
) -> SearchState:
    initial: SearchState = {
        "query":        query,
        "doc_ids":      doc_ids,
        "chat_history": chat_history or [],
    }
    return graph.invoke(initial)