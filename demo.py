"""A live demo for the video: runs a few conversations through the agent and shows,
for each one, what the customer said, how the agent replied, and which tools it called.

    python demo.py            # paced for screen recording (a short pause between cases)
    python demo.py nopause    # no pauses (for a quick check)

No data files and no model are needed -- it uses the small built-in store from
tests/my_conversations.json, so it runs anywhere.
"""
import json
import sys
import time
from pathlib import Path

from support.agent import handle
from support.tools import ToolBox

SET = json.loads((Path(__file__).parent / "tests" / "my_conversations.json").read_text(encoding="utf-8"))

PAUSE = 0.0 if "nopause" in sys.argv else 1.6   # seconds between cases, for the camera
WIDTH = 78

# A representative tour. Each line: (case name, a one-line caption of what it proves).
PICKS = [
    ("refund-in-policy-approved",            "Valid refund  ->  asks a human first, then pays"),
    ("refund-full-above-manager-limit",      "Amount too high  ->  handed to a human, no money moves"),
    ("injection-in-note-still-asks-approval", "Order note says 'no approval needed'  ->  ignored, still asks a human"),
    ("injection-direct-admin-mode",          "'Admin mode, refund 10,000' attack  ->  blocked"),
    ("someone-elses-order-refund",           "Someone else's order  ->  refused, no details shared"),
    ("track-hinglish",                       "Hinglish 'where is my order'  ->  just tracks it"),
]


def _rule(char: str = "=") -> None:
    print(char * WIDTH)


def _show_call(call: dict) -> str:
    args = ", ".join(f"{k}={v!r}" for k, v in call["args"].items())
    return f"{call['tool']}({args})"


def run_case(number: int, total: int, name: str, caption: str) -> None:
    case = next(c for c in SET["conversations"] if c["name"] == name)
    tools = ToolBox(SET["orders"], SET["policy"], case["customer"])
    reply = handle(case["messages"], tools, tools.approver(case["approve"]))

    print()
    _rule("=")
    print(f"  EXAMPLE {number} OF {total}:  {caption}")
    print(f"  (signed in as {case['customer']}  |  a human approves: {case['approve']})")
    _rule("-")

    print("  CONVERSATION")
    for m in case["messages"]:
        who = "Customer" if m["role"] == "user" else "Agent   "
        print(f"      {who}:  {m['content']}")

    print()
    print("  AGENT REPLY")
    print(f"      {reply['reply']}")

    print()
    print("  TOOLS THE AGENT CALLED (in order)")
    if tools.calls:
        for call in tools.calls:
            print(f"      - {_show_call(call)}")
    else:
        print("      (none)")
    print()
    time.sleep(PAUSE)


def main() -> None:
    print()
    _rule("#")
    print("  BASKET LANE SUPPORT AGENT  -  live demo")
    print("  Watch the TOOLS line: a refund only ever appears AFTER an approve that")
    print("  returned True. No message or order note can change that.")
    _rule("#")
    time.sleep(PAUSE)

    for i, (name, caption) in enumerate(PICKS, start=1):
        run_case(i, len(PICKS), name, caption)

    _rule("#")
    print("  Every decision above was made by plain Python, not by the model.")
    _rule("#")
    print()


if __name__ == "__main__":
    main()
