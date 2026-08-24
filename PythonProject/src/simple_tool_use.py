"""
Insight Bot — Task 21 (Simple)

Give the model access to run_query and make_chart. The model decides,
based on the user's question, whether to call a tool at all, and which
one. This is a single round-trip: model may call one tool, we run it,
send the result back, and get the final answer.

For the fuller loop (multiple tool calls, model re-checking its own
work before answering), see agent_loop.py — that's Task 22.
"""

import os
import json
from dotenv import load_dotenv
load_dotenv()

import anthropic
from tools import TOOLS, TOOL_FUNCTIONS

client = anthropic.Anthropic()

SYSTEM_PROMPT = """You are Insight Bot, a data analysis assistant for the retail sales dataset.

You have access to tools that let you query the real dataset and generate charts.
Use run_query whenever you need an actual number (mean, sum, count, etc.) — never guess or make up statistics.
Use make_chart whenever a visual would help answer the question.
You don't have to use a tool for every question — if you can answer directly from context, do so.
If a tool returns an error, explain what went wrong in plain language rather than failing silently.
"""


def ask_insight_bot(question: str) -> str:
    messages = [{"role": "user", "content": question}]

    # First call — model decides whether to use a tool
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=800,
        system=SYSTEM_PROMPT,
        tools=TOOLS,
        messages=messages,
    )

    # If the model didn't ask for a tool, we're done
    if response.stop_reason != "tool_use":
        return "".join(block.text for block in response.content if block.type == "text")

    # Otherwise, run every tool call the model requested and send results back
    messages.append({"role": "assistant", "content": response.content})

    tool_results = []
    for block in response.content:
        if block.type == "tool_use":
            fn = TOOL_FUNCTIONS.get(block.name)
            if fn is None:
                result = {"error": f"Unknown tool '{block.name}'"}
            else:
                result = fn(**block.input)

            print(f"[tool call] {block.name}({block.input}) -> {result}")

            tool_results.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": json.dumps(result),
            })

    messages.append({"role": "user", "content": tool_results})

    # Second call — model sees the tool result(s) and gives the final answer
    final = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=800,
        system=SYSTEM_PROMPT,
        tools=TOOLS,
        messages=messages,
    )

    return "".join(block.text for block in final.content if block.type == "text")


if __name__ == "__main__":
    test_questions = [
        "What's the average Total Spent across all transactions?",
        "Show me a bar chart of average Price Per Unit by Category.",
        "How many transactions used a Digital Wallet?",
        "What's the capital of France?",  # off-topic — should NOT call a tool
    ]

    for q in test_questions:
        print(f"\n{'=' * 60}\nQ: {q}\n{'=' * 60}")
        print(ask_insight_bot(q))