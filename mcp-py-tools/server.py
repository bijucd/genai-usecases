# server.py
import logging
from mcp.server.fastmcp import FastMCP

# Configure logging
logging.basicConfig(
    filename='server.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

mcp = FastMCP("Greeting Server")

@mcp.tool()
def greet(name: str) -> str:
    """Greet a person by name"""
    logging.info(f"CUSTOM: Server received: name={name}")  # Add prefix to identify your logs
    return f"Hello, {name}!"

if __name__ == "__main__":
    mcp.run(transport="stdio")
