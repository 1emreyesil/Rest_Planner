# 🛬 Rest Planner

**Layover rest-time calculator for cabin crew.**

Crew schedules are published in UTC, but rest happens in local time. Rest Planner takes a destination airport and the arrival / departure times in UTC, then tells you:

- how long the layover is,
- the local arrival and departure times at the destination,
- how many of those hours fall in **daylight** and how many in **darkness**,
- a day-by-day breakdown with local sunrise and sunset times.

That makes it easier to plan sleep, jet-lag recovery and time outside before the next duty.

> The app's interface is in Turkish.

## Features

- Lookup of ~9,000 airports by IATA code (`IST`, `JFK`, `NRT`, …)
- Timezone detected automatically from the airport's coordinates, with daylight-saving time handled
- Daylight/night split computed per local day from real sunrise and sunset times
- Handles midnight sun and polar night (e.g. `LYR`, Svalbard)
- Calculation logic separated from the UI and covered by tests

## Quick start

```bash
git clone https://github.com/1emreyesil/Rest_Planner.git
cd Rest_Planner
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Then open http://localhost:8501.

You can also open the repo in **GitHub Codespaces**. The dev container installs the dependencies and starts the app for you.

## Example

| Input | Value |
|---|---|
| Airport | `NRT` (Narita, Tokyo) |
| Arrival (UTC) | 1 Dec 2026, 09:00 |
| Departure (UTC) | 3 Dec 2026, 01:30 |

Result: **40 h 30 min** layover, local 18:00 → 10:30, with **13 h 53 min of daylight** and **26 h 37 min of night**.

## Project structure

```
.
├── app.py                  # Streamlit user interface
├── rest_planner/
│   └── core.py             # Airport lookup, timezone and daylight/night calculations
├── data/
│   └── airports.csv        # Slim airport table (IATA code, name, city, country, coordinates)
├── scripts/
│   └── build_airports.py   # Rebuilds data/airports.csv from the full source dataset
├── tests/
│   └── test_core.py        # Unit tests (pytest)
├── requirements.txt
└── requirements-dev.txt
```

## Running the tests

```bash
pip install -r requirements-dev.txt
pytest
```

## Updating the airport data

`data/airports.csv` is generated from the [airport-codes dataset](https://datahub.io/core/airport-codes), which is based on [OurAirports](https://ourairports.com/data/). To refresh it, download the full CSV and run:

```bash
python scripts/build_airports.py airport-codes.csv data/airports.csv
```

## Tech stack

[Streamlit](https://streamlit.io) · [pandas](https://pandas.pydata.org) · [timezonefinder](https://github.com/jannikmi/timezonefinder) · [Astral](https://github.com/sffjunkie/astral)

## Limitations

- Times are entered in UTC. Use your roster's UTC/GMT times, not local times.
- "Daylight" means the time between sunrise and sunset. Twilight counts as night.
- This is a planning aid, not a replacement for official flight time limitation (FTL) rules.
