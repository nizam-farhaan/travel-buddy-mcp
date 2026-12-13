"""Travel Buddy: an MCP server that helps Claude plan trips.

This file is the MCP layer: it tells Claude which tools exist.
"""

from mcp.server.mcpserver import MCPServer

# Create the server. The name is what Claude Desktop shows.
mcp = MCPServer("travel-buddy")


@mcp.tool()
def hello(name: str) -> str:
    """Say hello. Use this to check that the Travel Buddy server is working."""
    return f"Hello {name}, Travel Buddy is ready!"


# Start the server when we run: uv run server.py
# "stdio" = talk to Claude Desktop through standard input/output.
if __name__ == "__main__":
    mcp.run("stdio")
