"""The workers: plain Python functions that call free travel APIs (and save trip notes).

There is NO MCP in this file. Each function:
  1. calls one API with `requests`
  2. keeps only the useful parts of the reply
  3. returns a small dict, or a "Sorry, ..." message if something goes wrong
So you can test these functions on their own, without Claude.
"""

import json
from pathlib import Path

import requests

TIMEOUT = 10   # seconds to wait for an API before giving up

# Say who we are. Some APIs (like Wikipedia) block requests with no proper name.
HEADERS = {"User-Agent": "travel-buddy-mcp/1.0 (student teaching project)"}


def get_weather(city: str) -> dict | str:
    """3-day forecast for a city, from Open-Meteo."""
    try:
        # Step 1: turn the city name into a map position (latitude, longitude).
        places = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": city, "count": 1},
            headers=HEADERS,
            timeout=TIMEOUT,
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
            headers=HEADERS,
            timeout=TIMEOUT,
        ).json()
    except requests.RequestException:
        return "Sorry, the weather service isn't answering right now."

    if "daily" not in forecast:   # the API answered with an error instead of a forecast
        return "Sorry, the weather service couldn't make a forecast for that place."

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


def convert_currency(amount: float, from_currency: str, to_currency: str) -> dict | str:
    """Convert money using today's rates from Frankfurter (European Central Bank data)."""
    from_currency, to_currency = from_currency.upper(), to_currency.upper()   # "inr" -> "INR"
    if from_currency == to_currency:
        return {"amount": amount, "from": from_currency, "to": to_currency, "result": amount}
    try:
        response = requests.get(
            "https://api.frankfurter.dev/v1/latest",
            params={"amount": amount, "from": from_currency, "to": to_currency},
            headers=HEADERS,
            timeout=TIMEOUT,
        )
    except requests.RequestException:
        return "Sorry, the currency service isn't answering right now."
    if response.status_code != 200:   # 404 = a currency code it doesn't know
        return f"Sorry, I couldn't convert {from_currency} to {to_currency}. Check the 3-letter codes, e.g. INR, USD, JPY."
    data = response.json()
    return {"amount": amount, "from": from_currency, "to": to_currency,
            "result": data["rates"][to_currency], "rate_date": data["date"]}


def about_city(city: str) -> dict | str:
    """A short summary of a city from Wikipedia."""
    title = city.strip().replace(" ", "_")   # Wikipedia page names use _ for spaces
    try:
        response = requests.get(
            f"https://en.wikipedia.org/api/rest_v1/page/summary/{title}",
            headers=HEADERS,
            timeout=TIMEOUT,
        )
    except requests.RequestException:
        return "Sorry, Wikipedia isn't answering right now."
    if response.status_code != 200:   # 404 = no page with that name
        return f"Sorry, I couldn't find a Wikipedia page for '{city}'."
    page = response.json()
    if page["type"] == "disambiguation":   # e.g. "Mercury": planet, element or god?
        return f"'{city}' could mean several things. Try a more specific name."
    return {"title": page["title"], "description": page.get("description", ""),
            "summary": page["extract"], "link": page["content_urls"]["desktop"]["page"]}


def public_holidays(country_code: str, year: int) -> list | str:
    """Public holidays in a country for one year, from Nager.Date."""
    country_code = country_code.upper()
    try:
        response = requests.get(
            f"https://date.nager.at/api/v3/PublicHolidays/{year}/{country_code}",
            headers=HEADERS,
            timeout=TIMEOUT,
        )
    except requests.RequestException:
        return "Sorry, the holidays service isn't answering right now."
    # 404 = unknown code; 204 = known country with no data (India, for example)
    if response.status_code != 200:
        return f"Sorry, no holiday data for '{country_code}'. Use a 2-letter code like JP or US (not every country is covered)."
    return [{"date": h["date"], "name": h["name"], "local_name": h["localName"]} for h in response.json()]


def list_currencies() -> dict | str:
    """All currency codes Frankfurter supports, e.g. {"INR": "Indian Rupee", ...}."""
    try:
        response = requests.get("https://api.frankfurter.dev/v1/currencies", headers=HEADERS, timeout=TIMEOUT)
    except requests.RequestException:
        return "Sorry, the currency service isn't answering right now."
    return response.json()


# ---------------------------------------------------------------------------
# Trip notes: saved in notes.json, next to this file (no internet needed).
# This is the only part of the project that CHANGES something on disk.
# ---------------------------------------------------------------------------

# Next to this file, NOT the "current folder": Claude Desktop starts us from its own folder.
NOTES_FILE = Path(__file__).parent / "notes.json"


def _read_notes() -> dict:
    """All notes as {trip: [note, note, ...]}. An empty dict if nothing is saved yet."""
    if not NOTES_FILE.exists():
        return {}
    return json.loads(NOTES_FILE.read_text(encoding="utf-8"))


def save_note(trip: str, note: str) -> str:
    """Add one note to a trip and save the file."""
    trip = trip.strip().lower()   # "Tokyo" and "tokyo " are the same trip
    notes = _read_notes()
    notes.setdefault(trip, []).append(note)   # create the trip's list the first time
    NOTES_FILE.write_text(json.dumps(notes, indent=2, ensure_ascii=False), encoding="utf-8")
    return f"Saved. The '{trip}' trip now has {len(notes[trip])} note(s)."


def list_notes(trip: str) -> list | str:
    """All notes saved for one trip."""
    trip = trip.strip().lower()
    notes = _read_notes().get(trip)
    if not notes:
        return f"No notes saved for '{trip}' yet."
    return notes
