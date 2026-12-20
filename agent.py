"""
The agent loop: send the question to the LLM, run any tools it asks for,
feed results back, repeat until it gives a final answer.
"""

import json
import os

from anthropic import Anthropic

from tools import TOOL_FUNCTIONS, TOOL_SCHEMAS

MODEL = os.getenv("MODEL", "claude-sonnet-5-5")

SYSTEM_PROMPT = """You are an equity research assistant. You answer questions about
stocks by calling tools to gather data, then reasoning over it.

Rules:
- Only cite numbers that came from tool results. Never use numbers from memory.
- If a tool returns an error or a field is null, say the data is unavailable.
- Call every tool needed to answer well. For a full analysis, check both
  price history and fundamentals.
- When comparing companies, gather data for each one.

Format your final answer as:

## Summary
2-3 sentence answer to the question.

## Rating
Buy / Hold / Sell, with confidence Low / Medium / High.

## Key Points
Bullet points, each citing the specific metric it's based on.

## Risks
Bullet points.

## Data Used
Which tools and periods the analysis relied on.

End with: "This is an automated analysis for educational purposes, not financial advice."
"""


def run_tool(name: str, args: dict) -> dict:
    func = TOOL_FUNCTIONS.get(name)
    if func is None:
        return {"error": f"Unknown tool: {name}"}
    try:
        return func(**args)
    except Exception as e:  # keep the agent alive if a data source fails
        return {"error": f"{type(e).__name__}: {e}"}


def run_agent(question: str, max_steps: int = 8, verbose: bool = True) -> str:
    client = Anthropic()  # reads ANTHROPIC_API_KEY from the environment
    messages = [{"role": "user", "content": question}]

    for _ in range(max_steps):
        response = client.messages.create(
            model=MODEL,
            max_tokens=2000,
            system=SYSTEM_PROMPT,
            tools=TOOL_SCHEMAS,
            messages=messages,
        )
        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason != "tool_use":
            return "".join(b.text for b in response.content if b.type == "text")

        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                if verbose:
                    print(f"  -> {block.name}({json.dumps(block.input)})")
                result = run_tool(block.name, block.input)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": json.dumps(result, default=str),
                })
        messages.append({"role": "user", "content": tool_results})

    return "Stopped: the agent hit the max step limit without a final answer."
