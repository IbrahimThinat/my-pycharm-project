"""
src/test_chart_renderer.py
---------------------------------------------------------------------
Integration test for the chart rendering system.
"""

from renderer import render_chart

def run_test():
    print("=" * 65)
    print("TESTING CHART RENDERER")
    print("=" * 65)

    # Simulated output from Insight Bot LLM
    mock_question = "Show me total spending by product category."
    mock_chart_spec = {
        "chart_type": "bar",
        "x_axis": "Category",
        "y_axis": "Total Spent",
        "title": "Total Spend by Category"
    }

    print(f"Question: {mock_question}")
    print(f"Spec: {mock_chart_spec}\n")

    try:
        output_file = render_chart(mock_chart_spec, output_filename="visual_output.png")
        print(f"\nRender Test Passed! Image saved to: {output_file}")
    except Exception as e:
        print(f"\nRender Test Failed: {e}")

if __name__ == "__main__":
    run_test()