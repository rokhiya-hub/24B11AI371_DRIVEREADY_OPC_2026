"""Qalamora order workflow with a human approval interrupt."""
from typing import Any, TypedDict
from uuid import uuid4

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

from tools import create_order_extractor, save_order


class QalamoraState(TypedDict, total=False):
    message: str
    request_id: str
    order: dict[str, Any]
    approved: bool
    reply: str


def build_graph(
    extractor: Any = None,
    checkpointer: Any = None,
    order_writer: Any = save_order,
) -> Any:
    current_extractor = extractor

    def sales(state: QalamoraState) -> dict[str, Any]:
        nonlocal current_extractor
        if current_extractor is None:
            current_extractor = create_order_extractor()
        request = current_extractor.invoke(state["message"])
        order = request.model_dump() if hasattr(request, "model_dump") else dict(request)
        order["request_id"] = state.get("request_id", str(uuid4()))
        return {"order": order}

    def owner_approval(state: QalamoraState) -> dict[str, bool]:
        decision = interrupt(
            {
                "question": "Approve this Qalamora request?",
                "order": state["order"],
            }
        )
        return {"approved": str(decision).strip().casefold() in {"yes", "y"}}

    def operations(state: QalamoraState) -> dict[str, str]:
        order_writer(state["order"])
        return {
            "reply": (
                f"Your {state['order']['product_type']} request has been approved "
                "and recorded. Qalamora will contact you to confirm availability, "
                "quote, and pickup details."
            )
        }

    def decline(_: QalamoraState) -> dict[str, str]:
        return {
            "reply": (
                "Qalamora couldn't approve this request yet. The owner will "
                "contact you; nothing has been recorded as approved."
            )
        }

    def after_approval(state: QalamoraState) -> str:
        return "operations" if state["approved"] else "decline"

    builder = StateGraph(QalamoraState)
    builder.add_node("sales", sales)
    builder.add_node("owner_approval", owner_approval)
    builder.add_node("operations", operations)
    builder.add_node("decline", decline)
    builder.add_edge(START, "sales")
    builder.add_edge("sales", "owner_approval")
    builder.add_conditional_edges(
        "owner_approval",
        after_approval,
        {"operations": "operations", "decline": "decline"},
    )
    builder.add_edge("operations", END)
    builder.add_edge("decline", END)
    return builder.compile(checkpointer=checkpointer or InMemorySaver())
