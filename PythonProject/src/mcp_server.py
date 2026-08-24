import pandas as pd
from fastmcp import FastMCP

mcp = FastMCP("InsightBot Analytics Server")

df = pd.read_csv(r"C:\Users\IbrahimAlthinat\PycharmProjects\PythonProject\retail_store_sales_cleaned.csv")

@mcp.tool()
def run_query(query_code: str) -> str:
    """Executes pandas Python code against the retail dataset and returns the output."""
    try:
        local_vars = {"df": df}
        exec(query_code, {}, local_vars)
        return str(local_vars.get("result", "Execution completed without 'result' variable."))
    except Exception as e:
        return f"Error executing query: {str(e)}"

if __name__ == "__main__":
    mcp.run(transport="stdio")
