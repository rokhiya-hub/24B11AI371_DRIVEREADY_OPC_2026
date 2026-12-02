"""Offline tests for Qalamora's approval and interrupt workflow."""
import csv
import sqlite3
import tempfile
import unittest
from pathlib import Path
from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt
from pydantic import ValidationError

from graph import build_graph
from models import CommissionRequest
from tools import save_order


class FakeExtractor:
    def __init__(self, request: CommissionRequest) -> None:
        self.request = request

    def invoke(self, _: str) -> CommissionRequest:
        return self.request


def make_request(quantity: int = 2) -> CommissionRequest:
    return CommissionRequest(
        customer_name="Rokhiya",
        product_type="bookmark",
        quantity=quantity,
        requested_date="24 Dec",
        personalized_text="R.B.",
        design_notes="Blue floral border",
    )


class ApprovalGraphTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.orders_path = Path(self.temp_dir.name) / "orders.csv"
        self.graph = build_graph(
            extractor=FakeExtractor(make_request()),
            checkpointer=InMemorySaver(),
            order_writer=lambda order: save_order(order, self.orders_path),
        )
        self.config = {"configurable": {"thread_id": "test-request-1"}}

    def rows(self) -> list[dict[str, str]]:
        if not self.orders_path.exists():
            return []
        with self.orders_path.open(encoding="utf-8", newline="") as file:
            return list(csv.DictReader(file))

    def test_yes_saves_only_after_owner_resumes(self) -> None:
        paused = self.graph.invoke(
            {"message": "Two calligraphy bookmarks for 24 Dec"}, self.config
        )
        self.assertIn("__interrupt__", paused)
        self.assertEqual(self.rows(), [])

        result = self.graph.invoke(Command(resume="yes"), self.config)

        self.assertEqual(len(self.rows()), 1)
        self.assertEqual(self.rows()[0]["quantity"], "2")
        self.assertIn("approved and recorded", result["reply"])

    def test_no_does_not_save_order(self) -> None:
        self.graph.invoke({"message": "Two calligraphy bookmarks"}, self.config)

        result = self.graph.invoke(Command(resume="no"), self.config)

        self.assertEqual(self.rows(), [])
        self.assertIn("nothing has been recorded as approved", result["reply"])

    def test_sqlite_checkpoint_resumes_after_reopening_connection(self) -> None:
        checkpoint_path = Path(self.temp_dir.name) / "checkpoints.sqlite"
        first_connection = sqlite3.connect(checkpoint_path, check_same_thread=False)
        try:
            first_saver = SqliteSaver(first_connection)
            first_saver.setup()
            first_graph = build_graph(
                extractor=FakeExtractor(make_request()),
                checkpointer=first_saver,
                order_writer=lambda order: save_order(order, self.orders_path),
            )
            first_graph.invoke(
                {"message": "Two calligraphy bookmarks"}, self.config
            )
        finally:
            first_connection.close()

        second_connection = sqlite3.connect(checkpoint_path, check_same_thread=False)
        try:
            second_saver = SqliteSaver(second_connection)
            second_saver.setup()
            resumed_graph = build_graph(
                checkpointer=second_saver,
                order_writer=lambda order: save_order(order, self.orders_path),
            )
            result = resumed_graph.invoke(Command(resume="yes"), self.config)
        finally:
            second_connection.close()

        self.assertEqual(len(self.rows()), 1)
        self.assertIn("approved and recorded", result["reply"])

    def test_invalid_quantity_is_rejected_by_handoff_model(self) -> None:
        with self.assertRaises(ValidationError):
            make_request(quantity=0)


class UnsafeApprovalState(TypedDict, total=False):
    order: dict[str, object]
    approved: bool


class InterruptReplayLessonTests(unittest.TestCase):
    def test_side_effect_before_interrupt_runs_again_when_resumed(self) -> None:
        temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(temp_dir.cleanup)
        orders_path = Path(temp_dir.name) / "unsafe-orders.csv"

        def unsafe_approval(state: UnsafeApprovalState) -> dict[str, bool]:
            save_order(state["order"], orders_path)
            decision = interrupt("Approve?")
            return {"approved": str(decision).casefold() == "yes"}

        def route(state: UnsafeApprovalState) -> str:
            return "done" if state["approved"] else "done"

        builder = StateGraph(UnsafeApprovalState)
        builder.add_node("unsafe_approval", unsafe_approval)
        builder.add_node("done", lambda _: {})
        builder.add_edge(START, "unsafe_approval")
        builder.add_conditional_edges("unsafe_approval", route, {"done": "done"})
        builder.add_edge("done", END)
        unsafe_graph = builder.compile(checkpointer=InMemorySaver())
        config = {"configurable": {"thread_id": "unsafe-demo"}}
        order = {
            "request_id": "unsafe-demo",
            **make_request().model_dump(),
        }

        unsafe_graph.invoke({"order": order}, config)
        self.assertEqual(len(self._read_rows(orders_path)), 1)

        unsafe_graph.invoke(Command(resume="yes"), config)

        self.assertEqual(len(self._read_rows(orders_path)), 2)

    @staticmethod
    def _read_rows(path: Path) -> list[dict[str, str]]:
        with path.open(encoding="utf-8", newline="") as file:
            return list(csv.DictReader(file))


if __name__ == "__main__":
    unittest.main()
