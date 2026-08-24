"""
Insight Bot — Task 25 (Challenging), part 2: combined agent

Extends the Step 7 LangGraph agent with a THIRD tool: retrieve_docs, backed
by the embedding vector store in vector_store.py. Now the model has three
tools total:
    run_query      -> structured data (real stats from the CSV)
    make_chart     -> structured data (a rendered chart)
    retrieve_docs  -> unstructured data (reference documents)

For a mixed question ("What's the average Total Spent, and does the data
profile mention any caveats about that field?"), the model can call
run_query AND retrieve_docs in the same conversation before giving one
answer that draws on both sources.

Install once (if not already done for Step 7 / Task 25 part 1):
    pip install langgraph langchain-anthropic sentence-transformers numpy
"""

import json
from dotenv import load_dotenv
load_dotenv()

from typing import Annotated, TypedDict
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import AnyMessage, SystemMessage, HumanMessage, ToolMessage
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END

from tools import run_query as _run_query, make_chart as _make_chart
from vector_store import get_vector_store


# ---------------------------------------------------------------------------
# Wrap the Step 7 tools + a new retrieval tool as LangChain tools
# ---------------------------------------------------------------------------

@tool
def run_query(metric: str, group_by: str = None, agg: str = "mean",
              filter_column: str = None, filter_value: str = None) -> str:
    """Compute a real statistic (mean, sum, count, median, min, max) from the
    cleaned retail sales dataset, optionally grouped by a category and/or filtered."""
    return json.dumps(_run_query(metric, group_by, agg, filter_column, filter_value))


@tool
def make_chart(chart_type: str, x: str, y: str = None, group_by: str = None) -> str:
    """Render a chart (bar, box, hist, or scatter) from the cleaned dataset
    and save it as a PNG. Use this whenever a visual would help the answer."""
    return json.dumps(_make_chart(chart_type, x, y, group_by))


@tool
def retrieve_docs(query: str) -> str:
    """Search the reference documents (data profile, EDA findings write-up,
    FAQ) for passages relevant to the query. Use this for questions about
    data definitions, known limitations, methodology, or anything that
    wouldn't be answered by a live number from the dataset itself."""
    store = get_vector_store()
    results = store.search(query, top_k=3)
    if not results:
        return json.dumps({"error": "No reference documents available or no relevant match found."})
    return json.dumps([
        {"source": r["source"], "excerpt": r["text"], "relevance": round(r["score"], 3)}
        for r in results
    ])


TOOLS = [run_query, make_chart, retrieve_docs]
TOOLS_BY_NAME = {t.name: t for t in TOOLS}


# ---------------------------------------------------------------------------
# Graph state
# ---------------------------------------------------------------------------

class AgentState(TypedDict):
    messages: Annotated[list[AnyMessage], lambda a, b: a + b]


SYSTEM_PROMPT = """You are Insight Bot, a data analysis assistant for the retail sales dataset.

You have THREE tools:
  - run_query: get a real, live statistic from the structured dataset
  - make_chart: render a chart from the structured dataset
  - retrieve_docs: search unstructured reference documents (data profile, EDA
    findings write-up, FAQ) for definitions, caveats, or written context

Some questions need only one tool. Some need a mix — for example, a question
about a number AND what that number means or any caveats about it may need
both run_query (or a known finding) and retrieve_docs. Call whatever tools
you need, in whatever order makes sense, before giving one final answer that
clearly draws on both structured and unstructured sources when both are used.

Never invent a statistic or a document excerpt — only state what a tool
actually returned. If neither source has the answer, say so.
"""

llm = ChatAnthropic(model="claude-sonnet-4-6", max_tokens=900).bind_tools(TOOLS)


def agent_node(state: AgentState) -> AgentState:
    messages = state["messages"]
    if not any(isinstance(m, SystemMessage) for m in messages):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages
    response = llm.invoke(messages)
    return {"messages": [response]}


def tools_node(state: AgentState) -> AgentState:
    last_message = state["messages"][-1]
    results = []
    for call in last_message.tool_calls:
        tool_fn = TOOLS_BY_NAME[call["name"]]
        output = tool_fn.invoke(call["args"])
        print(f"[tool call] {call['name']}({call['args']})")
        results.append(ToolMessage(content=output, tool_call_id=call["id"]))
    return {"messages": results}


def should_continue(state: AgentState) -> str:
    last_message = state["messages"][-1]
    if getattr(last_message, "tool_calls", None):
        return "tools"
    return END


graph = StateGraph(AgentState)
graph.add_node("agent", agent_node)
graph.add_node("tools", tools_node)
graph.set_entry_point("agent")
graph.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
graph.add_edge("tools", "agent")

rag_agent_graph = graph.compile()


def ask_insight_bot(question: str) -> str:
    result = rag_agent_graph.invoke({"messages": [HumanMessage(content=question)]})
    return result["messages"][-1].content


if __name__ == "__main__":
    test_questions = [
        # Pure structured — should use run_query only
        "What's the average Total Spent?",
        # Pure unstructured — should use retrieve_docs only
        "What data quality issues were noted in the data profile?",
        # Mixed — should use both in one answer
        "What's the average Price Per Unit, and does the findings write-up mention anything unusual about pricing?",
    ]

    for q in test_questions:
        print(f"\n{'=' * 60}\nQ: {q}\n{'=' * 60}")
        print(ask_insight_bot(q))