"""
src/renderer.py
---------------------------------------------------------------------
Parses LLM chart_spec JSON, runs a targeted data query using the cleaned CSV,
and renders a styled Matplotlib/Seaborn image artifact.
"""

import os
import json
import io
import contextlib
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = BASE_DIR / "retail_store_sales_cleaned.csv"


def execute_python_query(code: str) -> str:
    """Executes Python code against retail_store_sales_cleaned.csv and captures stdout."""
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"Dataset missing at: {CSV_PATH}")

    df = pd.read_csv(CSV_PATH)

    # Safe execution environment containing the loaded dataframe
    local_scope = {"df": df, "pd": pd}
    stdout_capture = io.StringIO()

    with contextlib.redirect_stdout(stdout_capture):
        exec(code, local_scope, local_scope)

    return stdout_capture.getvalue()


def render_chart(chart_spec: dict, output_filename: str = "visual_output.png") -> str:
    """
    Parses a chart_spec dictionary, fetches data, plots it using Seaborn,
    and saves the image to file.

    Expected spec keys:
      - chart_type: 'bar', 'line', 'scatter', etc.
      - x_axis: column name for X axis
      - y_axis: column name for Y axis
      - title: optional title
    """
    chart_type = chart_spec.get("chart_type", "bar").lower()
    x_axis = chart_spec.get("x_axis")
    y_axis = chart_spec.get("y_axis")
    title = chart_spec.get("title", f"{y_axis} by {x_axis}")

    if not x_axis or not y_axis:
        raise ValueError("chart_spec must contain both 'x_axis' and 'y_axis'.")

    # 1. Build pandas code to query and aggregate data
    if chart_type in ["bar", "col", "column"]:
        query_code = (
            f"temp_df = df[['{x_axis}', '{y_axis}']].dropna().copy()\n"
            f"chart_data = temp_df.groupby('{x_axis}', as_index=False)['{y_axis}'].sum()\n"
            f"print(chart_data.to_json(orient='split', index=False))"
        )
    elif chart_type == "line":
        query_code = (
            f"temp_df = df[['{x_axis}', '{y_axis}']].dropna().copy()\n"
            f"temp_df['{x_axis}'] = pd.to_datetime(temp_df['{x_axis}'], errors='coerce')\n"
            f"chart_data = temp_df.groupby('{x_axis}', as_index=False)['{y_axis}'].sum().sort_values('{x_axis}')\n"
            f"print(chart_data.to_json(orient='split', index=False))"
        )
    else:
        # Default fallback query
        query_code = (
            f"chart_data = df[['{x_axis}', '{y_axis}']].dropna().head(50)\n"
            f"print(chart_data.to_json(orient='split', index=False))"
        )

    print(f"[INFO] Executing data query for chart...")
    raw_json_output = execute_python_query(query_code)

    if not raw_json_output.strip():
        raise ValueError("Data query returned empty result.")

    # 2. Parse query results back into DataFrame
    parsed_data = json.loads(raw_json_output)
    data_df = pd.DataFrame(data=parsed_data["data"], columns=parsed_data["columns"])

    print(f"[INFO] Query returned {len(data_df)} rows. Rendering {chart_type.upper()} chart...")

    # 3. Setup Seaborn/Matplotlib styling
    sns.set_theme(style="whitegrid")
    fig, ax = plt.subplots(figsize=(10, 6))

    # Plot based on chart_type
    if chart_type in ["bar", "col", "column"]:
        sns.barplot(data=data_df, x=x_axis, y=y_axis, ax=ax, palette="viridis")
        plt.xticks(rotation=45, ha="right")
    elif chart_type == "line":
        sns.lineplot(data=data_df, x=x_axis, y=y_axis, ax=ax, marker="o", color="#2b5c8f", linewidth=2.5)
        plt.xticks(rotation=45, ha="right")
    else:
        sns.scatterplot(data=data_df, x=x_axis, y=y_axis, ax=ax, color="#2b5c8f")

    # Titles and formatting
    ax.set_title(title, fontsize=14, fontweight="bold", pad=15)
    ax.set_xlabel(x_axis, fontsize=11, labelpad=10)
    ax.set_ylabel(y_axis, fontsize=11, labelpad=10)
    plt.tight_layout()

    # 4. Save image artifact
    output_path = BASE_DIR / output_filename
    plt.savefig(output_path, dpi=300)
    plt.close()

    print(f"[SUCCESS] Chart generated successfully: {output_path}")
    return str(output_path)