"""
Insight Bot — Tools (Step 7)

Two real tools the LLM can call:
  1. run_query   — pulls real stats from the cleaned dataset (not the static findings.json)
  2. make_chart  — renders a chart from the data and saves it to outputs/charts

Both are plain Python functions PLUS an Anthropic-format "tool schema" describing
them, so the model knows what arguments to pass.
"""

import os
import json
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

DATA_PATH = r"C:\Users\IbrahimAlthinat\PycharmProjects\PythonProject\retail_store_sales_cleaned.csv"
CHART_DIR = r"C:\Users\IbrahimAlthinat\PycharmProjects\PythonProject\outputs\charts"

os.makedirs(CHART_DIR, exist_ok=True)
sns.set_style("whitegrid")

_df = None
def get_df():
    """Lazy-load the dataset once and cache it."""
    global _df
    if _df is None:
        _df = pd.read_csv(DATA_PATH)
    return _df


# ---------------------------------------------------------------------------
# TOOL 1 — run_query
# ---------------------------------------------------------------------------

def run_query(metric: str, group_by: str = None, agg: str = "mean", filter_column: str = None, filter_value: str = None) -> dict:
    """
    Compute a real statistic from the cleaned dataset on demand.

    Args:
        metric: numeric column to aggregate, e.g. "Total Spent"
        group_by: optional categorical column to group by, e.g. "Category"
        agg: aggregation type — "mean", "sum", "count", "median", "min", "max"
        filter_column: optional column to filter rows on before aggregating
        filter_value: value to filter filter_column by

    Returns:
        dict with the result, always JSON-serializable.
    """
    df = get_df()

    if metric not in df.columns:
        return {"error": f"Column '{metric}' not found in dataset.", "available_columns": df.columns.tolist()}

    working = df
    if filter_column and filter_value is not None:
        if filter_column not in df.columns:
            return {"error": f"Filter column '{filter_column}' not found.", "available_columns": df.columns.tolist()}
        working = working[working[filter_column] == filter_value]
        if working.empty:
            return {"error": f"No rows match {filter_column} == {filter_value}"}

    valid_aggs = {"mean", "sum", "count", "median", "min", "max"}
    if agg not in valid_aggs:
        return {"error": f"Unsupported agg '{agg}'. Use one of {valid_aggs}"}

    if group_by:
        if group_by not in df.columns:
            return {"error": f"group_by column '{group_by}' not found.", "available_columns": df.columns.tolist()}
        grouped = getattr(working.groupby(group_by)[metric], agg)()
        return {
            "metric": metric,
            "group_by": group_by,
            "agg": agg,
            "result": grouped.round(3).to_dict(),
            "row_count": int(len(working)),
        }
    else:
        value = getattr(working[metric], agg)()
        return {
            "metric": metric,
            "agg": agg,
            "result": round(float(value), 3),
            "row_count": int(len(working)),
        }


# ---------------------------------------------------------------------------
# TOOL 2 — make_chart
# ---------------------------------------------------------------------------

def make_chart(chart_type: str, x: str, y: str = None, group_by: str = None) -> dict:
    """
    Render a chart from the cleaned dataset and save it as a PNG.

    Args:
        chart_type: "bar" | "box" | "hist" | "scatter"
        x: column for the x-axis (or the single column for "hist")
        y: column for the y-axis (required for "box", "scatter"; optional for "bar")
        group_by: optional column to color/split by (used for "bar" aggregation)

    Returns:
        dict with the saved file path, so the caller can attach it to the answer.
    """
    df = get_df()

    for col in [c for c in [x, y, group_by] if c]:
        if col not in df.columns:
            return {"error": f"Column '{col}' not found.", "available_columns": df.columns.tolist()}

    plt.figure(figsize=(8, 5))

    try:
        if chart_type == "bar":
            if y:
                data = df.groupby(x)[y].mean().sort_values(ascending=False)
                sns.barplot(x=data.index, y=data.values)
                plt.ylabel(f"Mean {y}")
            else:
                sns.countplot(data=df, x=x, order=df[x].value_counts().index)
            plt.xticks(rotation=45, ha="right")

        elif chart_type == "box":
            if not y:
                return {"error": "'box' chart requires both x and y."}
            sns.boxplot(data=df, x=x, y=y)
            plt.xticks(rotation=45, ha="right")

        elif chart_type == "hist":
            sns.histplot(df[x], kde=True)

        elif chart_type == "scatter":
            if not y:
                return {"error": "'scatter' chart requires both x and y."}
            sns.scatterplot(data=df, x=x, y=y, hue=group_by if group_by else None)

        else:
            return {"error": f"Unsupported chart_type '{chart_type}'. Use bar, box, hist, or scatter."}

        plt.title(f"{chart_type.title()} — {x}" + (f" vs {y}" if y else ""))
        plt.tight_layout()

        filename = f"{chart_type}_{x}" + (f"_{y}" if y else "") + ".png"
        filename = filename.replace(" ", "_")
        filepath = os.path.join(CHART_DIR, filename)
        plt.savefig(filepath)
        plt.close()

        return {"chart_path": filepath, "chart_type": chart_type, "x": x, "y": y}

    except Exception as e:
        plt.close()
        return {"error": str(e)}


# ---------------------------------------------------------------------------
# Anthropic tool schemas — describe both functions to the model
# ---------------------------------------------------------------------------

TOOLS = [
    {
        "name": "run_query",
        "description": "Compute a real statistic (mean, sum, count, median, min, max) from the cleaned retail sales dataset, optionally grouped by a category and/or filtered.",
        "input_schema": {
            "type": "object",
            "properties": {
                "metric": {"type": "string", "description": "Numeric column to aggregate, e.g. 'Total Spent', 'Price Per Unit', 'Quantity'"},
                "group_by": {"type": "string", "description": "Optional categorical column to group by, e.g. 'Category', 'Payment Method', 'Item'"},
                "agg": {"type": "string", "enum": ["mean", "sum", "count", "median", "min", "max"], "description": "Aggregation to apply. Default 'mean'."},
                "filter_column": {"type": "string", "description": "Optional column to filter rows on before aggregating."},
                "filter_value": {"type": "string", "description": "Value to filter filter_column by."},
            },
            "required": ["metric"],
        },
    },
    {
        "name": "make_chart",
        "description": "Render a chart from the cleaned dataset and save it as a PNG file. Use this whenever a visual would help answer the question.",
        "input_schema": {
            "type": "object",
            "properties": {
                "chart_type": {"type": "string", "enum": ["bar", "box", "hist", "scatter"]},
                "x": {"type": "string", "description": "Column for the x-axis (or the single column for a histogram)."},
                "y": {"type": "string", "description": "Column for the y-axis. Required for box and scatter charts."},
                "group_by": {"type": "string", "description": "Optional column to color/split points by (scatter only)."},
            },
            "required": ["chart_type", "x"],
        },
    },
]

# Dispatch table so the agent loop can call the right Python function by name
TOOL_FUNCTIONS = {
    "run_query": run_query,
    "make_chart": make_chart,
}