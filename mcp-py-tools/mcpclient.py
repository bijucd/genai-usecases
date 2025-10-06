# client.py
import asyncio
from contextlib import AsyncExitStack
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    exit_stack = AsyncExitStack()
    
    # Configure server parameters
    server_params = StdioServerParameters(
        command="python",
        args=["server.py"],
        env=None
    )
    
    # Connect to server via stdio
    stdio_transport = await exit_stack.enter_async_context(
        stdio_client(server_params)
    )
    stdio, write = stdio_transport
    
    # Create session
    session = await exit_stack.enter_async_context(
        ClientSession(stdio, write)
    )
    
    # Initialize connection
    await session.initialize()
    
    # List available tools
    response = await session.list_tools()
    tools = response.tools
    print("Available tools:", [tool.name for tool in tools])
    
    # Call the greet tool
    result = await session.call_tool("greet", {"name": "Alice"})
    print(f"Result: {result.content}")
    
    # Cleanup
    await exit_stack.aclose()

if __name__ == "__main__":
    asyncio.run(main())
