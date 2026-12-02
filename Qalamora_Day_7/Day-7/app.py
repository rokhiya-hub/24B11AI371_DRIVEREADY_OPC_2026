"""Run Qalamora's owner-approved order workflow from the terminal."""
import argparse
import sqlite3
from pathlib import Path
from uuid import uuid4

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command

from graph import build_graph
from tools import ROOT

CHECKPOINT_FILE = ROOT / "data" / "checkpoints.sqlite"


def ask_owner() -> str:
    while True:
        answer = input("Owner decision (yes/no): ").strip().casefold()
        if answer in {"yes", "y", "no", "n"}:
            return answer
        print("Please enter yes or no.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--resume",
        metavar="THREAD_ID",
        help="Resume a paused request using its printed thread ID.",
    )
    args = parser.parse_args()

    CHECKPOINT_FILE.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(CHECKPOINT_FILE, check_same_thread=False)
    try:
        checkpointer = SqliteSaver(connection)
        checkpointer.setup()
        graph = build_graph(checkpointer=checkpointer)

        if args.resume:
            config = {"configurable": {"thread_id": args.resume}}
            result = graph.invoke(Command(resume=ask_owner()), config)
            print("Qalamora:", result["reply"])
            return

        while True:
            message = input("\nCustomer (or 'quit'): ").strip()
            if message.casefold() == "quit":
                break
            if not message:
                continue

            thread_id = str(uuid4())
            config = {"configurable": {"thread_id": thread_id}}
            result = graph.invoke({"message": message}, config)
            if "__interrupt__" in result:
                order = result["__interrupt__"][0].value["order"]
                print(
                    "OWNER REVIEW:",
                    f"{order['customer_name']} · {order['quantity']} x "
                    f"{order['product_type']} · requested {order['requested_date']}",
                )
                print(f"Resume after restart with: python app.py --resume {thread_id}")
                result = graph.invoke(Command(resume=ask_owner()), config)
            print("Qalamora:", result["reply"])
    finally:
        connection.close()


if __name__ == "__main__":
    main()
