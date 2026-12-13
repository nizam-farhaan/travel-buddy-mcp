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


@mcp.tool()
def convert_currency(amount: float, from_currency: str, to_currency: str) -> dict | str:
    """Convert money between currencies using today's exchange rate.

    Use this for questions like "How much is 10,000 rupees in yen?".
    Currencies are 3-letter codes, e.g. INR (Indian rupee), USD, EUR, JPY, GBP.
    Example: convert_currency(10000, "INR", "JPY")
    """
    return travel_apis.convert_currency(amount, from_currency, to_currency)


@mcp.tool()
def about_city(city: str) -> dict | str:
    """Get a short description of a city from Wikipedia.

    Use this when the user asks what a place is like or wants background before a trip.
    Example: about_city("Kyoto")
    """
    return travel_apis.about_city(city)


@mcp.tool()
def public_holidays(country_code: str, year: int) -> list | str:
    """List the public holidays of a country in a given year.

    Use this to check if a trip falls on a holiday (busy places, closed shops).
    country_code is a 2-letter code, e.g. JP (Japan), US, GB, SG.
    Note: some countries, including India, are not covered by this data.
    Example: public_holidays("JP", 2026)
    """
    return travel_apis.public_holidays(country_code, year)


@mcp.tool()
def save_note(trip: str, note: str) -> str:
    """Save a note for a trip, e.g. something to pack or a place to visit.

    This tool CHANGES data: only use it when the user asks to save or remember something.
    Example: save_note("tokyo", "Pack an umbrella")
    """
    return travel_apis.save_note(trip, note)


@mcp.tool()
def list_notes(trip: str) -> list | str:
    """Show all saved notes for a trip.

    Use this when the user asks what they saved or planned for a trip.
    Example: list_notes("tokyo")
    """
    return travel_apis.list_notes(trip)


# ---------------------------------------------------------------------------
# Resources: data the app (or user) can READ. Claude doesn't "call" these;
# the app loads them, like opening a reference page.
# ---------------------------------------------------------------------------

@mcp.resource("travel://currencies")
def currencies() -> dict | str:
    """Every currency code the converter understands, with its full name."""
    return travel_apis.list_currencies()


# {trip} in the address makes this a TEMPLATE: travel://notes/tokyo, travel://notes/paris, ...
@mcp.resource("travel://notes/{trip}")
def trip_notes(trip: str) -> list | str:
    """The saved notes for one trip."""
    return travel_apis.list_notes(trip)


# ---------------------------------------------------------------------------
# Prompt: a ready-made instruction the USER picks from a menu in the app.
# It is just text: it tells Claude which tools to use, in which order.
# ---------------------------------------------------------------------------

@mcp.prompt()
def plan_trip(city: str, country_code: str, budget: str = "10000 INR") -> str:
    """Plan a short trip to a city using live weather, money, holiday and city information."""
    return f"""Help me plan a trip to {city} (country code {country_code}). My budget is {budget}.

Use the Travel Buddy tools:
1. about_city to tell me briefly what {city} is like.
2. get_weather for the next 3 days, and tell me what to wear.
3. convert_currency to show my budget in the local currency.
4. public_holidays for {country_code} this year, and warn me about any holiday in the next 2 weeks.
5. save_note with the 3 most useful tips, under the trip name "{city}".

Only use numbers that the tools return. If a tool says "Sorry", tell me and carry on."""


# Start the server when we run: uv run server.py
# "stdio" = talk to Claude Desktop through standard input/output.
if __name__ == "__main__":
    mcp.run("stdio")
