"""
Insight Bot — Task 22 (Challenging)

A small LangGraph agent with 3 nodes:
    agent  -> decides: call a tool, or give the final answer
    tools  -> executes whatever tool(s) the agent asked for
    (loop back to agent, or END if no tool was requested)

This lets the model chain tool calls — e.g. run_query first to check a
number, THEN make_chart to visualize it, before giving one final answer —
instead of being limited to a single tool call like Task 21.

Install once:
    pip install langgraph langchain-anthropic
"""

import os
import json
from dotenv import load_dotenv
load_dotenv()
vf
from typing import Annotated, TypedDict
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import AnyMessage, SystemMessage, HumanMessage, ToolMessage
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages

from tools import run_query as _run_query, make_chart as _make_chart


# ---------------------------------------------------------------------------
# Wrap the plain Python functions from tools.py as LangChain tools
# (same underlying logic — just adding the decorator + type hints LangChain needs)
# ---------------------------------------------------------------------------

@tool
def run_query(metric: str, group_by: str = None, agg: str = "mean",
              filter_column: str = None, filter_value: str = None) -> str:
    """Compute a real statistic (mean, sum, count, median, min, max) from the
    cleaned retail sales dataset, optionally grouped by a category and/or filtered."""
    result = _run_query(metric, group_by, agg, filter_column, filter_value)
    return json.dumps(result)


@tool
def make_chart(chart_type: str, x: str, y: str = None, group_by: str = None) -> str:
    """Render a chart (bar, box, hist, or scatter) from the cleaned dataset
    and save it as a PNG. Use this whenever a visual would help the answer."""
    result = _make_chart(chart_type, x, y, group_by)
    return json.dumps(result)


TOOLS = [run_query, make_chart]
TOOLS_BY_NAME = {t.name: t for t in TOOLS}


# ---------------------------------------------------------------------------
# Graph state — just a running list of messages
# ---------------------------------------------------------------------------

class AgentState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]


SYSTEM_PROMPT = """You are Insight Bot, a data analysis assistant for the retail sales dataset.

You have tools to query real statistics and render charts. You may call a tool,
look at its result, and decide you need ANOTHER tool call before you can answer
well (e.g. check a number with run_query, then visualize it with make_chart).

Only call the tools you actually need. When you have enough information, give
a clear, concise final answer grounded in the tool results — never invent numbers.
If a question is unrelated to the dataset, answer directly without using a tool.
"""

llm = ChatAnthropic(model="claude-sonnet-4-6", max_tokens=800).bind_tools(TOOLS)


# ---------------------------------------------------------------------------
# Node 1 — agent: ask the model what to do next
# ---------------------------------------------------------------------------

def agent_node(state: AgentState) -> AgentState:
    messages = state["messages"]
    if not any(isinstance(m, SystemMessage) for m in messages):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages
    response = llm.invoke(messages)
    return {"messages": [response]}


# ---------------------------------------------------------------------------
# Node 2 — tools: execute whatever tool call(s) the agent just requested
# ---------------------------------------------------------------------------

def tools_node(state: AgentState) -> AgentState:
    last_message = state["messages"][-1]
    results = []
    for call in last_message.tool_calls:
        tool_fn = TOOLS_BY_NAME[call["name"]]
        output = tool_fn.invoke(call["args"])
        print(f"[tool call] {call['name']}({call['args']}) -> {output}")
        results.append(ToolMessage(content=output, tool_call_id=call["id"]))
    return {"messages": results}


# ---------------------------------------------------------------------------
# Routing — after the agent node, either loop to tools or end
# ---------------------------------------------------------------------------

def should_continue(state: AgentState) -> str:
    last_message = state["messages"][-1]
    if getattr(last_message, "tool_calls", None):
        return "tools"
    return END


# ---------------------------------------------------------------------------
# Assemble the graph: agent <-> tools, agent -> END
# ---------------------------------------------------------------------------

graph = StateGraph(AgentState)
graph.add_node("agent", agent_node)
graph.add_node("tools", tools_node)
graph.set_entry_point("agent")
graph.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
graph.add_edge("tools", "agent")  # after running tools, let the agent decide again

insight_bot_graph = graph.compile()


# ---------------------------------------------------------------------------
# Convenience wrapper for calling the whole graph with one question
# ---------------------------------------------------------------------------

def ask_insight_bot(question: str) -> str:
    result = insight_bot_graph.invoke({"messages": [HumanMessage(content=question)]})
    final_message = result["messages"][-1]
    return final_message.content


if __name__ == "__main__":
    test_questions = [
        "What's the average Total Spent, and can you chart it by Category?",
        "Is there a category with unusually high average Price Per Unit? Check the numbers and show me a chart.",
        "What's the capital of France?",
    ]

    for q in test_questions:
        print(f"\n{'=' * 60}\nQ: {q}\n{'=' * 60}")
        print(ask_insight_bot(q))