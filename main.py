"""
Run the agent from the command line.

  python main.py "Is MSFT overvalued right now?"
  python main.py            (interactive mode)
"""

import sys

from dotenv import load_dotenv

load_dotenv()  # must run before importing the agent so MODEL/API key are set

from agent import run_agent  # noqa: E402


def ask(question: str):
    print("\nThinking...")
    print(run_agent(question))
    print()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        ask(" ".join(sys.argv[1:]))
    else:
        print("Stock research agent. Type a question, or 'quit' to exit.")
        while True:
            q = input("\n> ").strip()
            if q.lower() in {"quit", "exit", "q"}:
                break
            if q:
                ask(q)
