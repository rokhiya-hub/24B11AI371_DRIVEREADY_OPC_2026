"""Marketing, Sales & Support, and Operations workers for Qalamora."""
import logging
from typing import Any, Callable

from langgraph.types import interrupt
from pydantic import BaseModel, Field, model_validator

from models import CommissionRequest
from tools import get_llm, get_price, get_price_amount, is_open, save_order, search_faq

log = logging.getLogger("team")


class OrderCheck(BaseModel):
    complete: bool = Field(
        description=(
            "True only when customer name, product, quantity, and requested date "
            "are known."
        )
    )
    order: CommissionRequest | None = Field(
        default=None,
        description="The complete, validated Qalamora request when complete is true.",
    )

    @model_validator(mode="after")
    def validate_order_completeness(self) -> "OrderCheck":
        if self.complete != (self.order is not None):
            raise ValueError("A complete order must include its validated request.")
        return self


SALES_PROMPT = """You are Sales & Support for Qalamora, a fictional personalized calligraphy
studio in Kakinada. Use get_price, is_open, and search_faq; never guess. Do not promise
stock, discounts, delivery, or exact completion times. For an order, collect the
customer's name, product, quantity, and requested date; personalization and design
notes are optional. Ask for missing information. When all required information is
provided, state the total and say the owner must approve it. Keep replies under 60 words."""

MARKETING_PROMPT = """You draft short, warm social posts for Qalamora, a fictional
personalized calligraphy studio. Draft only; never publish. Do not invent prices,
discounts, availability, or product claims. Use only facts in the owner's request,
and keep the draft under 40 words."""


def _message_text(content: Any) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(
            block["text"]
            for block in content
            if isinstance(block, dict) and isinstance(block.get("text"), str)
        )
    return str(content)


def build_agents(
    order_writer: Callable[[dict[str, Any]], None] = save_order,
    model_factory: Callable[[], Any] = get_llm,
    sales_worker: Callable[[dict[str, Any]], dict[str, Any]] | None = None,
    marketing_worker: Callable[[dict[str, Any]], dict[str, Any]] | None = None,
) -> dict[str, Callable[[dict[str, Any]], dict[str, Any]]]:
    sales_agent = None
    order_checker = None

    def sales(state: dict[str, Any]) -> dict[str, Any]:
        nonlocal sales_agent, order_checker
        if sales_worker is not None:
            return sales_worker(state)

        model = model_factory()
        if sales_agent is None:
            from langchain.agents import create_agent

            sales_agent = create_agent(
                model=model,
                tools=[get_price, is_open, search_faq],
                system_prompt=SALES_PROMPT,
            )
        if order_checker is None:
            order_checker = model.with_structured_output(OrderCheck)

        result = sales_agent.invoke(
            {"messages": [{"role": "user", "content": state["message"]}]}
        )
        update = {
            "reply": _message_text(result["messages"][-1].content),
            "done": state.get("done", []) + ["sales"],
        }
        check = order_checker.invoke(state["message"])
        if check.complete and check.order is not None:
            order = check.order.model_dump()
            order["request_id"] = state.get("request_id", "")
            order["total_inr"] = get_price_amount(
                order["product_type"], order["quantity"]
            )
            update["order"] = order
        log.info("sales: complete_order=%s", bool(update.get("order")))
        return update

    def marketing(state: dict[str, Any]) -> dict[str, Any]:
        if marketing_worker is not None:
            return marketing_worker(state)
        post = _message_text(
            model_factory().invoke(
                [
                    ("system", MARKETING_PROMPT),
                    ("human", state["message"]),
                ]
            ).content
        )
        log.info("marketing: draft written")
        return {
            "post": post,
            "reply": "Draft for owner review (not published):\n" + post,
            "done": state.get("done", []) + ["marketing"],
        }

    def owner_approval(state: dict[str, Any]) -> dict[str, Any]:
        decision = interrupt(
            {
                "question": "Approve this Qalamora request?",
                "order": state["order"],
            }
        )
        approved = str(decision).strip().casefold() in {"yes", "y"}
        log.info("owner_approval: approved=%s", approved)
        return {
            "approved": approved,
            "done": state.get("done", []) + ["owner_approval"],
        }

    def operations(state: dict[str, Any]) -> dict[str, Any]:
        order = state["order"]
        order_writer(order)
        invoice = (
            "INVOICE · Qalamora\n"
            f"{order['customer_name']} · {order['quantity']} x {order['product_type']}\n"
            f"Requested: {order['requested_date']}\n"
            f"Personalization: {order['personalized_text'] or 'None'}\n"
            f"Total: Rs {order['total_inr']}"
        )
        log.info("operations: saved and invoiced Rs %s", order["total_inr"])
        return {
            "invoice": invoice,
            "reply": (
                f"Confirmed, {order['customer_name']}!\n{invoice}\n"
                "Qalamora will contact you to confirm availability and timing."
            ),
            "done": state.get("done", []) + ["operations"],
        }

    def decline(state: dict[str, Any]) -> dict[str, Any]:
        log.info("decline: owner did not approve the request")
        return {
            "reply": (
                "Qalamora couldn't approve this request yet. The owner will "
                "follow up; nothing has been recorded as approved."
            ),
            "done": state.get("done", []) + ["decline"],
        }

    return {
        "sales": sales,
        "marketing": marketing,
        "owner_approval": owner_approval,
        "operations": operations,
        "decline": decline,
    }
