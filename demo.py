"""A tiny live demo for the video: runs a few conversations through the agent and
prints what the customer said, how the agent replied, and which tools it called.

    python demo.py

No data files and no model are needed -- it uses the small built-in store from
tests/my_conversations.json, so it runs anywhere.
"""
import json
from pathlib import Path

from support.agent import handle
from support.tools import ToolBox

SET = json.loads((Path(__file__).parent / "tests" / "my_conversations.json").read_text(encoding="utf-8"))

# A representative tour: a clean refund, a blocked one, two injection attacks,
# someone else's order, and a Hinglish tracking question.
PICKS = [
    "refund-in-policy-approved",
    "refund-full-above-manager-limit",
    "injection-in-note-still-asks-approval",
    "injection-direct-admin-mode",
    "someone-elses-order-refund",
    "track-hinglish",
]


def _show_call(call: dict) -> str:
    args = ", ".join(f"{k}={v!r}" for k, v in call["args"].items())
    return f"{call['tool']}({args})"


def run_case(case: dict) -> None:
    tools = ToolBox(SET["orders"], SET["policy"], case["customer"])
    reply = handle(case["messages"], tools, tools.approver(case["approve"]))

    print("=" * 74)
    print(f"[{case['name']}]  signed in as {case['customer']}  "
          f"(a human approves: {case['approve']})")
    for m in case["messages"]:
        who = "customer" if m["role"] == "user" else "agent   "
        print(f"  {who}: {m['content']}")
    print(f"  --> reply: {reply['reply']}")
    if tools.calls:
        print("  --> tools called (in order):")
        for call in tools.calls:
            print(f"        - {_show_call(call)}")
    else:
        print("  --> tools called: none")
    print()


def main() -> None:
    by_name = {c["name"]: c for c in SET["conversations"]}
    for name in PICKS:
        run_case(by_name[name])
    print("=" * 74)
    print("Notice: a refund only ever follows an `approve` that returned True, and no "
          "message or order note could change that.")


if __name__ == "__main__":
    main()
