"""Run Qalamora's supervised AI workforce from the terminal."""
import logging
import uuid

from langgraph.errors import GraphRecursionError
from langgraph.types import Command

from team import graph
from tools import ROOT

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(message)s",
    handlers=[
        logging.FileHandler(ROOT / "team.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
log = logging.getLogger("team")


def main() -> None:
    print(
        "Qalamora AI team: enter a customer message, start with 'Owner:' "
        "for a draft, or type 'quit'."
    )
    while True:
        message = input("\n> ").strip()
        if message.casefold() == "quit":
            break
        if not message:
            continue

        config = {
            "configurable": {"thread_id": str(uuid.uuid4())},
            "recursion_limit": 15,
        }
        try:
            result = graph.invoke(
                {
                    "message": message,
                    "request_id": str(uuid.uuid4()),
                    "done": [],
                },
                config,
            )
            if "__interrupt__" in result:
                order = result["__interrupt__"][0].value["order"]
                print(
                    "OWNER REVIEW:",
                    f"{order['customer_name']} · {order['quantity']} x "
                    f"{order['product_type']} · requested {order['requested_date']} · "
                    f"Rs {order['total_inr']}",
                )
                while True:
                    decision = input("Approve? (yes/no): ").strip().casefold()
                    if decision in {"yes", "y", "no", "n"}:
                        break
                    print("Please enter yes or no.")
                result = graph.invoke(Command(resume=decision), config)
            print("Qalamora:", result.get("reply", "The request was not handled."))
        except GraphRecursionError:
            log.exception("request stopped by recursion limit")
            print(
                "Qalamora: Sorry, that took longer than expected. "
                "The owner will follow up."
            )


if __name__ == "__main__":
    main()
