"""Offline tests for Qalamora's supervisor and multi-agent workflow."""
import csv
import json
import tempfile
import unittest
from pathlib import Path
from typing import Any

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command
from pydantic import ValidationError

from agents import OrderCheck, build_agents
from team import Decision, build_team
from tools import get_price, get_price_amount, is_open, save_order, search_faq


class FakeDecider:
    def __init__(self, next_worker: str | None = None) -> None:
        self.next_worker = next_worker
        self.calls = 0

    def invoke(self, messages: list[tuple[str, str]]) -> Decision:
        self.calls += 1
        summary = json.loads(messages[1][1])
        next_worker = self.next_worker or (
            "marketing"
            if summary["message"].casefold().startswith("owner:")
            else "sales"
        )
        return Decision(next=next_worker, reason="offline test decision")


def fake_sales(state: dict[str, Any]) -> dict[str, Any]:
    update: dict[str, Any] = {
        "reply": "Qalamora is pickup-only in Kakinada.",
        "done": state.get("done", []) + ["sales"],
    }
    if "order" in state["message"].casefold():
        update["order"] = {
            "request_id": state["request_id"],
            "customer_name": "Ravi",
            "product_type": "bookmark",
            "quantity": 2,
            "requested_date": "24 Dec",
            "personalized_text": "R.B.",
            "design_notes": "",
            "total_inr": 198,
        }
    return update


def fake_marketing(state: dict[str, Any]) -> dict[str, Any]:
    post = "Celebrate your story with Qalamora's personalized calligraphy."
    return {
        "post": post,
        "reply": "Draft for owner review (not published):\n" + post,
        "done": state.get("done", []) + ["marketing"],
    }


class QalamoraToolTests(unittest.TestCase):
    def test_price_alias_and_quantity(self) -> None:
        self.assertEqual(
            get_price.invoke({"item": "bookmarks", "qty": 3}),
            "3 x bookmark = Rs 297",
        )
        self.assertEqual(get_price_amount("custom name frame"), 499)

    def test_invalid_quantity_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            get_price_amount("bookmark", 0)

    def test_complete_order_check_requires_validated_order(self) -> None:
        with self.assertRaises(ValidationError):
            OrderCheck(complete=True)

    def test_faq_and_hours_tools_use_qalamora_facts(self) -> None:
        self.assertIn("pickup-only", is_open.invoke({}))
        self.assertIn("48 hours", search_faq.invoke({"question": "Can I collect it tomorrow?"}))
        self.assertIn(
            "delivery is not available",
            search_faq.invoke({"question": "Do you deliver?"}),
        )


class SupervisorWorkflowTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.orders_path = Path(self.temp_dir.name) / "orders.csv"
        self.decider = FakeDecider()
        workers = build_agents(
            order_writer=lambda order: save_order(order, self.orders_path),
            sales_worker=fake_sales,
            marketing_worker=fake_marketing,
        )
        self.graph = build_team(
            decider=self.decider,
            workers=workers,
            checkpointer=InMemorySaver(),
        )
        self.config = {"configurable": {"thread_id": "day-8-test"}}

    def rows(self) -> list[dict[str, str]]:
        if not self.orders_path.exists():
            return []
        with self.orders_path.open(encoding="utf-8", newline="") as orders_file:
            return list(csv.DictReader(orders_file))

    def invoke(self, message: str) -> dict[str, Any]:
        return self.graph.invoke(
            {"message": message, "request_id": "day-8-test", "done": []},
            self.config,
        )

    def test_approved_order_is_saved_only_after_owner_resumes(self) -> None:
        paused = self.invoke("Ravi needs two bookmarks for his order")

        self.assertIn("__interrupt__", paused)
        self.assertEqual(self.rows(), [])
        self.assertEqual(self.decider.calls, 1)

        result = self.graph.invoke(Command(resume="yes"), self.config)

        self.assertEqual(len(self.rows()), 1)
        self.assertEqual(self.rows()[0]["total_inr"], "198")
        self.assertIn("INVOICE", result["reply"])
        self.assertTrue(result["approved"])
        self.assertEqual(self.decider.calls, 1)

    def test_declined_order_is_not_saved(self) -> None:
        self.invoke("Ravi needs two bookmarks for his order")

        result = self.graph.invoke(Command(resume="no"), self.config)

        self.assertEqual(self.rows(), [])
        self.assertIn("nothing has been recorded as approved", result["reply"])
        self.assertEqual(self.decider.calls, 1)

    def test_customer_question_finishes_without_owner_approval(self) -> None:
        result = self.invoke("Do you deliver?")

        self.assertNotIn("__interrupt__", result)
        self.assertIn("pickup-only", result["reply"])
        self.assertEqual(self.rows(), [])
        self.assertEqual(self.decider.calls, 1)

    def test_owner_request_routes_to_marketing_and_only_drafts(self) -> None:
        result = self.invoke("Owner: write a post about personalized calligraphy")

        self.assertIn("Draft for owner review", result["reply"])
        self.assertNotIn("__interrupt__", result)
        self.assertEqual(self.rows(), [])
        self.assertEqual(self.decider.calls, 1)

    def test_supervisor_cannot_send_incomplete_order_to_operations(self) -> None:
        self.decider.next_worker = "operations"

        with self.assertRaisesRegex(ValueError, "without a complete order"):
            self.invoke("Do you deliver?")


if __name__ == "__main__":
    unittest.main()
