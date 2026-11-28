from datetime import datetime, timedelta

import pytest

from rest_planner import find_airport, format_duration, load_airports, plan_stay


@pytest.fixture(scope="module")
def airports():
    return load_airports()


def test_lookup_is_case_insensitive(airports):
    ist = find_airport(airports, " ist ")
    assert ist is not None
    assert ist.country == "TR"
    assert ist.timezone_name == "Europe/Istanbul"


def test_unknown_code_returns_none(airports):
    assert find_airport(airports, "ZZZ") is None


def test_namibia_country_code_not_lost(airports):
    # "NA" must not be parsed as a missing value.
    assert find_airport(airports, "WDH").country == "NA"


@pytest.mark.parametrize(
    "code, tz",
    [("JFK", "America/New_York"), ("NRT", "Asia/Tokyo"), ("SYD", "Australia/Sydney")],
)
def test_coordinates_give_right_timezone(airports, code, tz):
    # Regression: lat/lon used to be read in the wrong order.
    assert find_airport(airports, code).timezone_name == tz


def test_daylight_plus_night_equals_total(airports):
    stay = plan_stay(find_airport(airports, "JFK"), datetime(2026, 6, 1, 14), datetime(2026, 6, 3, 22, 30))
    assert stay.total == timedelta(hours=56, minutes=30)
    assert stay.daylight + stay.night == stay.total
    assert sum((d.daylight + d.night for d in stay.days), timedelta()) == stay.total
    assert stay.arrival_local.hour == 10  # 14:00 UTC is 10:00 EDT


def test_short_daytime_stay_is_all_daylight(airports):
    # 10:00-14:00 UTC in Istanbul in June = 13:00-17:00 local, fully daylight.
    stay = plan_stay(find_airport(airports, "IST"), datetime(2026, 6, 15, 10), datetime(2026, 6, 15, 14))
    assert stay.daylight == timedelta(hours=4)
    assert stay.night == timedelta()


def test_midnight_sun_and_polar_night(airports):
    lyr = find_airport(airports, "LYR")  # Svalbard
    summer = plan_stay(lyr, datetime(2026, 6, 20), datetime(2026, 6, 22))
    assert summer.night == timedelta()
    winter = plan_stay(lyr, datetime(2026, 12, 20), datetime(2026, 12, 22))
    assert winter.daylight == timedelta()


def test_departure_before_arrival_raises(airports):
    with pytest.raises(ValueError):
        plan_stay(find_airport(airports, "IST"), datetime(2026, 1, 2), datetime(2026, 1, 1))


def test_format_duration():
    assert format_duration(timedelta(hours=26, minutes=5)) == "26 sa 05 dk"
