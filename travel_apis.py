"""The workers: plain Python functions that call free travel APIs.

There is NO MCP in this file. Each function:
  1. calls one API with `requests`
  2. keeps only the useful parts of the reply
  3. returns a small dict, or a "Sorry, ..." message if something goes wrong
So you can test these functions on their own, without Claude.
"""

import requests

TIMEOUT = 10   # seconds to wait for an API before giving up


def get_weather(city: str) -> dict | str:
    """3-day forecast for a city, from Open-Meteo."""
    try:
        # Step 1: turn the city name into a map position (latitude, longitude).
        places = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": city, "count": 1},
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
            timeout=TIMEOUT,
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
