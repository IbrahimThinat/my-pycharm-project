import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    # Points to your newly created mcp_server.py
    server_params = StdioServerParameters(
        command="python",
        args=["mcp_server.py"]
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # 1. Discover available tools
            tools = await session.list_tools()
            print("Discovered MCP Tools:", [tool.name for tool in tools.tools])

            # Calculate Total Revenue
            result = await session.call_tool(
                "run_query",
                arguments={"query_code": "result = df['Total Spent'].sum()"}
            )
            print("Total Revenue:", result.content[0].text)

            # 3. Make sure to print the result!
            print("Dataset Columns:", result.content[0].text)

if __name__ == "__main__":
    asyncio.run(main())