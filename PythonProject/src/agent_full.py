"""
src/agent_full.py
---------------------------------------------------------------------
Complete Insight Bot Agent Loop using Claude (Anthropic API).
"""

import os
import json
import re
from pathlib import Path
from anthropic import Anthropic
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Module imports
from rag_retriever import retrieve_context
from renderer import render_chart, execute_python_query

# Base paths
BASE_DIR = Path(__file__).resolve().parent.parent
FINDINGS_PATH = BASE_DIR / "findings.json"

# Initialize Anthropic client
api_key = os.environ.get("ANTHROPIC_API_KEY") or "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"
client = Anthropic(api_key=api_key)
# Replace:
# MODEL_NAME = "claude-3-5-sonnet-20240620"

# With:
# Replace:
# MODEL_NAME = "claude-3-5-sonnet-latest"

# With:
MODEL_NAME = "claude-sonnet-4-5"
MCP_TOOL_SCHEMA = {
    "name": "run_query",
    "description": "Executes Python pandas code against retail_store_sales_cleaned.csv (loaded as `df`) and returns stdout.",
    "input_schema": {
        "type": "object",
        "properties": {
            "query_code": {
                "type": "string",
                "description": "Python code block manipulating `df` and printing final output to console."
            }
        },
        "required": ["query_code"]
    }
}


def load_findings() -> str:
    """Loads pre-computed statistical findings if available."""
    if FINDINGS_PATH.exists():
        return FINDINGS_PATH.read_text(encoding="utf-8")
    return "{}"


def extract_and_render_chart(response_text: str) -> tuple[str, str | None]:
    """Scans response text for chart_spec JSON block and triggers renderer."""
    json_match = re.search(r"(\{[\s\S]*?\"chart_spec\"[\s\S]*?\})", response_text)

    if json_match:
        try:
            raw_json = json_match.group(1)
            parsed_data = json.loads(raw_json)
            chart_spec = parsed_data.get("chart_spec") or parsed_data
            if "x_axis" in chart_spec and "y_axis" in chart_spec:
                print("\n[INFO] Detected chart_spec in response. Triggering renderer.py...")
                image_path = render_chart(chart_spec, output_filename="visual_output.png")
                return response_text, image_path
        except Exception as e:
            print(f"\n[WARNING] Found chart_spec block but rendering failed: {e}")
    else:
        print("\n[INFO] No chart_spec block found in model output.")

    return response_text, None


def ask_insight_bot(question: str) -> dict:
    """Executes the Insight Bot agent loop with Claude."""
    print("=" * 70)
    print(f"QUESTION: {question}")
    print("=" * 70)

    findings_context = load_findings()
    rag_context = retrieve_context(question)

    system_prompt = (
        "You are Insight Bot, an AI data analytics assistant for retail store sales.\n"
        "Ground your answers in the provided context sources:\n"
        f"1. FINDINGS SUMMARY:\n{findings_context}\n\n"
        f"2. DOCUMENTATION (RAG):\n{rag_context}\n\n"
        "INSTRUCTIONS:\n"
        "- If the question requires computing a new metric, call `run_query`.\n"
        "- If the user asks for a chart or visual, append a JSON object at the end formatted like:\n"
        "{\n"
        '  "chart_spec": {\n'
        '    "chart_type": "bar",\n'
        '    "x_axis": "Category",\n'
        '    "y_axis": "Total Spent",\n'
        '    "title": "Total Spend by Category"\n'
        "  }\n"
        "}"
    )

    messages = [{"role": "user", "content": question}]

    # Initial Claude Call
    response = client.messages.create(
        model=MODEL_NAME,
        max_tokens=2048,
        system=system_prompt,
        messages=messages,
        tools=[MCP_TOOL_SCHEMA]
    )

    # Check for Tool Use
    tool_use_block = next((b for b in response.content if b.type == "tool_use"), None)

    if tool_use_block and tool_use_block.name == "run_query":
        query_code = tool_use_block.input.get("query_code", "")
        print(f"\n[AGENT DECISION] Tool Call Triggered: run_query")
        print(f"[CODE EXECUTION]\n{query_code.strip()}\n")

        try:
            query_result = execute_python_query(query_code)
        except Exception as e:
            query_result = f"Execution Error: {str(e)}"

        # Append assistant tool intent and user tool output
        messages.append({"role": "assistant", "content": response.content})
        messages.append({
            "role": "user",
            "content": [
                {
                    "type": "tool_result",
                    "tool_use_id": tool_use_block.id,
                    "content": query_result if query_result.strip() else "Executed successfully with no stdout output."
                }
            ]
        })

        # Follow-up Claude Call
        final_response = client.messages.create(
            model=MODEL_NAME,
            max_tokens=2048,
            system=system_prompt,
            messages=messages
        )
        final_text = "".join([b.text for b in final_response.content if b.type == "text"])
    else:
        final_text = "".join([b.text for b in response.content if b.type == "text"])

    clean_text, image_artifact = extract_and_render_chart(final_text)

    print(f"\n[ANSWER]:\n{clean_text}")
    if image_artifact:
        print(f"\n[IMAGE ARTIFACT SAVED]: {image_artifact}")

    return {"answer": clean_text, "image_artifact": image_artifact}


if __name__ == "__main__":
    test_q = "Can you show me a bar chart of total spending across product categories?"
    ask_insight_bot(test_q)