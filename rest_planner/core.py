"""Core calculations for Rest Planner, kept free of any Streamlit code."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd
from astral import Observer
from astral.sun import elevation, sun
from timezonefinder import TimezoneFinder

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "airports.csv"

_tf = TimezoneFinder()


@dataclass(frozen=True)
class Airport:
    iata: str
    name: str
    city: str
    country: str
    latitude: float
    longitude: float

    @property
    def timezone_name(self) -> str:
        tz = _tf.timezone_at(lat=self.latitude, lng=self.longitude)
        if tz is None:  # open sea etc.; fall back to the nearest zone
            tz = _tf.closest_timezone_at(lat=self.latitude, lng=self.longitude) or "UTC"
        return tz


@dataclass(frozen=True)
class DayBreakdown:
    day: date
    sunrise: datetime | None  # local time; None during polar day/night
    sunset: datetime | None
    daylight: timedelta  # daylight inside the stay on this day
    night: timedelta  # darkness inside the stay on this day


@dataclass(frozen=True)
class StaySummary:
    airport: Airport
    timezone_name: str
    arrival_local: datetime
    departure_local: datetime
    total: timedelta
    daylight: timedelta
    night: timedelta
    days: list[DayBreakdown]


def load_airports(path: Path = DATA_PATH) -> pd.DataFrame:
    # keep_default_na=False so Namibia's country code "NA" is not read as missing.
    df = pd.read_csv(path, keep_default_na=False, na_values=[""])
    return df.set_index("iata_code")


def find_airport(airports: pd.DataFrame, code: str) -> Airport | None:
    code = code.strip().upper()
    if code not in airports.index:
        return None
    row = airports.loc[code]
    return Airport(
        iata=code,
        name=row["name"],
        city=row["municipality"] if isinstance(row["municipality"], str) else "",
        country=row["iso_country"],
        latitude=float(row["latitude"]),
        longitude=float(row["longitude"]),
    )


def _daylight_window(observer: Observer, day: date, tz: ZoneInfo):
    """Return (sunrise, sunset) for a local day.

    During polar day the whole day counts as daylight and sunrise/sunset are
    None; during polar night the window is empty.
    """
    start = datetime.combine(day, datetime.min.time(), tzinfo=tz)
    end = start + timedelta(days=1)
    try:
        s = sun(observer, date=day, tzinfo=tz)
        return s["sunrise"], s["sunset"], s["sunrise"], s["sunset"]
    except ValueError:
        noon = start + timedelta(hours=12)
        if elevation(observer, noon) > 0:
            return None, None, start, end  # midnight sun
        return None, None, start, start  # polar night


def plan_stay(airport: Airport, arrival_utc: datetime, departure_utc: datetime) -> StaySummary:
    """Split a layover into daylight and night hours in the airport's local time.

    ``arrival_utc`` and ``departure_utc`` may be naive (treated as UTC) or aware.
    """
    if arrival_utc.tzinfo is None:
        arrival_utc = arrival_utc.replace(tzinfo=timezone.utc)
    if departure_utc.tzinfo is None:
        departure_utc = departure_utc.replace(tzinfo=timezone.utc)
    if departure_utc <= arrival_utc:
        raise ValueError("Dönüş zamanı varış zamanından sonra olmalı.")

    tz_name = airport.timezone_name
    tz = ZoneInfo(tz_name)
    arrival = arrival_utc.astimezone(tz)
    departure = departure_utc.astimezone(tz)
    observer = Observer(latitude=airport.latitude, longitude=airport.longitude)

    days: list[DayBreakdown] = []
    total_daylight = timedelta()
    day = arrival.date()
    while day <= departure.date():
        day_start = max(arrival, datetime.combine(day, datetime.min.time(), tzinfo=tz))
        day_end = min(departure, datetime.combine(day + timedelta(days=1), datetime.min.time(), tzinfo=tz))

        sunrise, sunset, light_start, light_end = _daylight_window(observer, day, tz)
        overlap_start = max(day_start, light_start)
        overlap_end = min(day_end, light_end)
        daylight = max(overlap_end - overlap_start, timedelta())
        in_stay = max(day_end - day_start, timedelta())

        if in_stay > timedelta():
            days.append(DayBreakdown(day, sunrise, sunset, daylight, in_stay - daylight))
            total_daylight += daylight
        day += timedelta(days=1)

    total = departure - arrival
    return StaySummary(
        airport=airport,
        timezone_name=tz_name,
        arrival_local=arrival,
        departure_local=departure,
        total=total,
        daylight=total_daylight,
        night=total - total_daylight,
        days=days,
    )


def format_duration(td: timedelta) -> str:
    minutes = round(td.total_seconds() / 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours} sa {minutes:02d} dk"
