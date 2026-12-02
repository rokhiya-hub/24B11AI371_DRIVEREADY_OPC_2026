"""Supervisor and LangGraph wiring for Qalamora's AI workforce."""
import json
import logging
from typing import Any, Callable, Literal, TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field

from agents import build_agents
from tools import get_llm

log = logging.getLogger("team")


class TeamState(TypedDict, total=False):
    message: str  # written by app; read by supervisor, sales, and marketing
    request_id: str  # written by app; read by sales and operations
    reply: str  # written by workers; read by app
    order: dict[str, Any]  # written by sales only; read by approval and operations
    approved: bool  # written by owner_approval only; read by supervisor
    invoice: str  # written by operations only; read by app
    post: str  # written by marketing only; read by owner through app
    done: list[str]  # appended by workers; read by supervisor
    next: str  # written by supervisor only; read by routing edge


class Decision(BaseModel):
    next: Literal["marketing", "sales", "operations", "FINISH"]
    reason: str = Field(description="One short reason for the routing decision.")


SUPERVISOR_PROMPT = """You supervise Qalamora's team. Choose the next job.
- marketing: the OWNER asks for a draft post, offer, or promotion (starts with "Owner:").
- sales: a CUSTOMER asks a question or gives an order request.
- operations: a complete order exists and Sales has finished.
- FINISH: no worker needs to act.
Each worker acts at most once per request. Owner approval is handled by a separate
mandatory graph step before Operations; never skip or imitate that approval."""


def _default_decider() -> Any:
    return get_llm().with_structured_output(Decision)


def build_team(
    decider: Any = None,
    workers: dict[str, Callable[[dict[str, Any]], dict[str, Any]]] | None = None,
    checkpointer: Any = None,
) -> Any:
    selected_workers = build_agents()
    if workers:
        selected_workers.update(workers)
    decision_model = decider

    def supervisor(state: TeamState) -> dict[str, str]:
        nonlocal decision_model
        done = state.get("done", [])
        if "approved" in state:
            next_worker, reason = "FINISH", "owner decision handled"
        elif "marketing" in done:
            next_worker, reason = "FINISH", "marketing draft ready for review"
        elif "sales" in done and not state.get("order"):
            next_worker, reason = "FINISH", "customer answered; no complete order"
        elif "sales" in done and state.get("order"):
            next_worker, reason = "operations", "complete order needs owner approval"
        elif "operations" in done:
            next_worker, reason = "FINISH", "order recorded"
        else:
            if decision_model is None:
                decision_model = _default_decider()
            summary = {
                "message": state["message"],
                "done": done,
                "has_order": "order" in state,
            }
            decision = decision_model.invoke(
                [
                    ("system", SUPERVISOR_PROMPT),
                    ("human", json.dumps(summary)),
                ]
            )
            next_worker, reason = decision.next, decision.reason
            if next_worker in done:
                raise ValueError(
                    f"Supervisor selected worker '{next_worker}' twice for one request."
                )
            if next_worker == "operations" and not state.get("order"):
                raise ValueError("Supervisor selected Operations without a complete order.")

        log.info("supervisor -> %s (%s)", next_worker, reason)
        return {"next": next_worker}

    def route(state: TeamState) -> str:
        return state["next"]

    def after_approval(state: TeamState) -> str:
        return "operations" if state["approved"] else "decline"

    builder = StateGraph(TeamState)
    for name in (
        "supervisor",
        "sales",
        "marketing",
        "owner_approval",
        "operations",
        "decline",
    ):
        builder.add_node(
            name,
            supervisor if name == "supervisor" else selected_workers[name],
        )
    builder.add_edge(START, "supervisor")
    builder.add_conditional_edges(
        "supervisor",
        route,
        {
            "sales": "sales",
            "marketing": "marketing",
            "operations": "owner_approval",
            "FINISH": END,
        },
    )
    builder.add_conditional_edges(
        "owner_approval",
        after_approval,
        {"operations": "operations", "decline": "decline"},
    )
    for name in ("sales", "marketing", "operations", "decline"):
        builder.add_edge(name, "supervisor")
    return builder.compile(checkpointer=checkpointer or InMemorySaver())


graph = build_team()
