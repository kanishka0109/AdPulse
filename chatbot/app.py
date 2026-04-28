"""CLI REPL for the chatbot.

Run: `python -m chatbot.app`

Type questions; type `exit` or Ctrl-D / Ctrl-C to quit.
"""

from __future__ import annotations

import sys

from chatbot.agent import build_agent
from pipeline.logging_config import configure_logging

BANNER = """
AdPulse Analyst — natural-language warehouse Q&A
Type a question. Type `exit` to quit.
"""


def main() -> None:
    configure_logging()
    try:
        agent = build_agent()
    except Exception as exc:  # noqa: BLE001
        print(f"Failed to start agent: {exc}", file=sys.stderr)
        sys.exit(1)

    print(BANNER)
    while True:
        try:
            q = input("you > ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if not q:
            continue
        if q.lower() in {"exit", "quit", ":q"}:
            return
        try:
            resp = agent.ask(q)
        except Exception as exc:  # noqa: BLE001
            print(f"  error: {exc}\n")
            continue
        if resp.error:
            print(f"  guardrail: {resp.error}")
        if resp.sql:
            print("\n  SQL ran:\n  " + resp.sql.replace("\n", "\n  "))
        if resp.rows_text:
            print("\n  Rows:\n  " + resp.rows_text.replace("\n", "\n  "))
        if resp.answer:
            print("\n  " + resp.answer.replace("\n", "\n  ") + "\n")


if __name__ == "__main__":
    main()
