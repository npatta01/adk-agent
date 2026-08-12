from __future__ import annotations

from workshop.tools import get_store_hours


def test_get_store_hours_returns_the_fixed_seattle_saturday_schedule() -> None:
    assert get_store_hours("Seattle Downtown", "Saturday") == {
        "status": "ok",
        "store_name": "Seattle Downtown",
        "day": "Saturday",
        "opens": "9:00 AM",
        "closes": "8:00 PM",
        "timezone": "America/Los_Angeles",
    }


def test_get_store_hours_normalizes_case_and_whitespace() -> None:
    result = get_store_hours("  seattle   DOWNTOWN ", " saturday ")

    assert result["status"] == "ok"
    assert result["store_name"] == "Seattle Downtown"
    assert result["day"] == "Saturday"
    assert result["closes"] == "8:00 PM"


def test_get_store_hours_reports_unknown_stores_with_available_choices() -> None:
    result = get_store_hours("Portland", "Saturday")

    assert result["status"] == "error"
    assert result["error"] == "unknown_store"
    assert result["store_name"] == "Portland"
    assert result["available_stores"] == [
        "Bellevue Marketplace",
        "Seattle Downtown",
    ]


def test_get_store_hours_reports_unsupported_days() -> None:
    result = get_store_hours("Seattle Downtown", "Funday")

    assert result["status"] == "error"
    assert result["error"] == "unsupported_day"
    assert result["day"] == "Funday"
    assert result["supported_days"] == [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday",
    ]
