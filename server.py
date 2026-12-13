"""Travel Buddy: an MCP server that helps Claude plan trips.

This file is the MCP layer: it tells Claude which tools exist.
"""

import requests
from mcp.server.mcpserver import MCPServer

# Create the server. The name is what Claude Desktop shows.
mcp = MCPServer("travel-buddy")


@mcp.tool()
def hello(name: str) -> str:
    """Say hello. Use this to check that the Travel Buddy server is working."""
    return f"Hello {name}, Travel Buddy is ready!"


@mcp.tool()
def get_weather(city: str) -> dict | str:
    """Get the weather forecast for the next 3 days in a city.

    Use this when the user asks about weather, temperature or rain.
    Example: get_weather("Tokyo")
    """
    try:
        # Step 1: turn the city name into a map position (latitude, longitude).
        places = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": city, "count": 1},
            timeout=10,
        ).json()
        if "results" not in places:   # the API leaves out "results" when nothing matches
            return f"Sorry, I couldn't find a city called '{city}'."
        place = places["results"][0]

        # Step 2: ask for the forecast at that position.
        forecast = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": place["latitude"],
                "longitude": place["longitude"],
                "daily": "temperature_2m_min,temperature_2m_max,precipitation_probability_max",
                "timezone": "auto",       # dates in the city's own time zone
                "forecast_days": 3,
            },
            timeout=10,
        ).json()
    except requests.RequestException:
        return "Sorry, the weather service isn't answering right now."

    # Step 3: keep only what Claude needs, one small dict per day.
    daily = forecast["daily"]
    days = []
    for i in range(len(daily["time"])):
        days.append({
            "date": daily["time"][i],
            "min_c": daily["temperature_2m_min"][i],
            "max_c": daily["temperature_2m_max"][i],
            "rain_chance_percent": daily["precipitation_probability_max"][i],
        })
    return {"city": place["name"], "country": place["country"], "days": days}


# Start the server when we run: uv run server.py
# "stdio" = talk to Claude Desktop through standard input/output.
if __name__ == "__main__":
    mcp.run("stdio")
