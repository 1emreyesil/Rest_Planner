<div align="center">

# 🛬 Rest Planner

**Figure out how much of your layover is daylight and how much is night, in local time, in seconds.**

[![Tests](https://github.com/1emreyesil/Rest_Planner/actions/workflows/tests.yml/badge.svg)](https://github.com/1emreyesil/Rest_Planner/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/built%20with-Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![Airports](https://img.shields.io/badge/airports-9%2C000%2B-0A7E8C)

<img src="docs/screenshots/nrt.png" alt="Rest Planner result for a Tokyo Narita layover" width="620">

</div>

---

## 💡 Why this exists

Cabin crew rosters are published in **UTC**, but your body, the hotel and the sun all run on **local time**.

Take a flight that lands at Tokyo Narita at **09:00 UTC**. That sounds like a morning arrival. It isn't: in Tokyo it is **18:00, and the sun set at 16:24**. Your first "day" in Tokyo is already over when you reach the hotel.

Before every layover, crew end up doing the same mental math, often right after a long-haul flight:

1. **Convert** the UTC arrival and departure to local time, with the right offset and daylight-saving rules.
2. **Look up** sunrise and sunset for each day of the stay.
3. **Work out** how many hours fall in daylight (time to go out) and how many in darkness (time to sleep).

That is slow and easy to get wrong when you are tired. Get it wrong and you plan a nap that lands on the only daylight hours of the trip, or a sightseeing day that happens in the dark.

Rest Planner does the whole calculation from three inputs: **airport code, arrival (UTC) and departure (UTC)**.

### ❤️ Who it's for

This is a small side project I built first and foremost for my girlfriend, who works as cabin crew, and for everyone like her who works under tough conditions: early check-ins, overnight flights, constant time-zone changes and body clocks that never quite settle.

If it saves a tired crew member a few minutes of mental math, or helps them catch a bit more sleep or sunlight on a layover, it has done its job.

## 📸 What it looks like

<table>
  <tr>
    <th align="center">🗽 New York JFK, summer</th>
    <th align="center">🗼 Tokyo NRT, winter</th>
    <th align="center">❄️ Svalbard LYR, midnight sun</th>
  </tr>
  <tr>
    <td><img src="docs/screenshots/jfk.png" alt="JFK layover result"></td>
    <td><img src="docs/screenshots/nrt.png" alt="NRT layover result"></td>
    <td><img src="docs/screenshots/lyr.png" alt="LYR layover result"></td>
  </tr>
  <tr>
    <td>Arrive 16:00 UTC → <b>12:00 local</b>. 31 h 45 min stay, <b>22 h 33 min of daylight</b>: plenty of time to go out.</td>
    <td>Arrive 09:00 UTC → <b>18:00 local</b>, after sunset. 40 h 30 min stay, but <b>26 h 37 min of it is night</b>.</td>
    <td>The sun never sets in late June, so the whole <b>44 h</b> stay is daylight. Polar night works too.</td>
  </tr>
</table>

## ✨ Features

- 🔎 **Airport lookup** for 9,000+ airports by IATA code (`IST`, `JFK`, `NRT`, …)
- 🕓 **Automatic timezone** from the airport's coordinates, with daylight-saving time handled
- ☀️ **Daylight / 🌙 night split** for the whole stay, based on real sunrise and sunset times
- 📅 **Day-by-day breakdown** in local time
- 🧭 **Edge cases covered**: midnight sun, polar night, stays that cross midnight or a DST change
- ✅ **Tested**: the calculation logic is separate from the UI and covered by unit tests

## 🚀 Quick start

```bash
git clone https://github.com/1emreyesil/Rest_Planner.git
cd Rest_Planner
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Open http://localhost:8501, type an airport code, enter your roster times in UTC and press **Calculate**.

Prefer not to install anything? Open the repo in **GitHub Codespaces**: the dev container installs everything and starts the app.

## ⚙️ How it works

```
IATA code ──► airports.csv ──► latitude / longitude
                                    │
                                    ├──► timezonefinder ──► local timezone ──► local arrival / departure
                                    │
                                    └──► Astral ──► sunrise & sunset for each local day
                                                        │
                    overlap of the stay with each day's daylight window ──► daylight / night hours
```

For each local calendar day the stay touches, the app intersects the stay with that day's sunrise-to-sunset window. Daylight is the sum of those overlaps, and night is the rest. When the sun never rises or never sets, the day counts as fully dark or fully light.

## 🗂️ Project structure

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
└── docs/screenshots/       # Images used in this README
```

## 🧪 Running the tests

```bash
pip install -r requirements-dev.txt
pytest
```

Tests also run automatically on every push and pull request via GitHub Actions.

## 🔄 Updating the airport data

`data/airports.csv` is generated from the [airport-codes dataset](https://datahub.io/core/airport-codes), which is based on [OurAirports](https://ourairports.com/data/). To refresh it, download the full CSV and run:

```bash
python scripts/build_airports.py airport-codes.csv data/airports.csv
```

## 🛠️ Tech stack

[Streamlit](https://streamlit.io) · [pandas](https://pandas.pydata.org) · [timezonefinder](https://github.com/jannikmi/timezonefinder) · [Astral](https://github.com/sffjunkie/astral)

## ⚠️ Limitations

- Times are entered in **UTC**. Use the UTC/GMT times from your roster, not local times.
- "Daylight" means sunrise to sunset. Twilight counts as night.
- This is a planning aid. It does not replace official flight time limitation (FTL) rules or your company's rest requirements.
