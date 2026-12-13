"""Travel Buddy: an MCP server that helps Claude plan trips.

This file is the MCP layer ONLY: it tells Claude which tools exist.
The real work happens in travel_apis.py.
"""

from mcp.server.mcpserver import MCPServer

import travel_apis

# Create the server. The name is what Claude Desktop shows.
mcp = MCPServer("travel-buddy")


@mcp.tool()
def hello(name: str) -> str:
    """Say hello. Use this to check that the Travel Buddy server is working."""
    return f"Hello {name}, Travel Buddy is ready!"


# Each tool is a thin wrapper: the docstring is for Claude, the work is in travel_apis.py.

@mcp.tool()
def get_weather(city: str) -> dict | str:
    """Get the weather forecast for the next 3 days in a city.

    Use this when the user asks about weather, temperature or rain.
    Example: get_weather("Tokyo")
    """
    return travel_apis.get_weather(city)


# Start the server when we run: uv run server.py
# "stdio" = talk to Claude Desktop through standard input/output.
if __name__ == "__main__":
    mcp.run("stdio")
