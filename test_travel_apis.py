"""Tests for travel_apis.py. They need NO internet, so they pass even when the Wi-Fi doesn't.

Run:  uv run pytest
"""

import travel_apis


def test_notes_are_saved_and_read_back(tmp_path, monkeypatch):
    # Use a temporary notes file, so tests never touch your real notes.json.
    monkeypatch.setattr(travel_apis, "NOTES_FILE", tmp_path / "notes.json")

    assert travel_apis.list_notes("Tokyo") == "No notes saved for 'tokyo' yet."
    travel_apis.save_note("Tokyo", "Pack an umbrella")
    travel_apis.save_note("tokyo ", "Try ramen")          # same trip: case and spaces ignored
    assert travel_apis.list_notes("TOKYO") == ["Pack an umbrella", "Try ramen"]


def test_converting_a_currency_to_itself_needs_no_api():
    result = travel_apis.convert_currency(500, "inr", "INR")
    assert result["result"] == 500
