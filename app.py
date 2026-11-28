"""Streamlit UI for Rest Planner.

Run with:  streamlit run app.py
"""

from datetime import datetime, time, timezone

import pandas as pd
import streamlit as st

from rest_planner import find_airport, format_duration, load_airports, plan_stay

st.set_page_config(page_title="Rest Planner – Layover Calculator", page_icon="🛬")


@st.cache_data
def airports() -> pd.DataFrame:
    return load_airports()


st.title("🛬 Rest Planner")
st.caption(
    "Enter your arrival and departure times in **UTC (GMT+0)** to see your layover "
    "in local time and how much of it falls in daylight and at night."
)

code = st.text_input("Airport IATA code", placeholder="e.g. JFK, NRT, CDG", max_chars=3)
airport = find_airport(airports(), code) if code else None

if code and airport is None:
    st.error(f"No airport found for “{code.upper()}”. Please enter a valid 3-letter IATA code.")

if airport:
    location = ", ".join(p for p in (airport.city, airport.country) if p)
    st.success(f"**{airport.name}** — {location}  \nTimezone: `{airport.timezone_name}`")

    today = datetime.now(timezone.utc).date()
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Arrival (UTC)**")
        arr_date = st.date_input("Date", value=today, key="arr_date")
        arr_time = st.time_input("Time", value=time(12, 0), step=300, key="arr_time")
    with col2:
        st.markdown("**Departure (UTC)**")
        dep_date = st.date_input("Date", value=today, key="dep_date")
        dep_time = st.time_input("Time", value=time(23, 0), step=300, key="dep_time")

    if st.button("Calculate ✈️", type="primary"):
        arrival = datetime.combine(arr_date, arr_time, tzinfo=timezone.utc)
        departure = datetime.combine(dep_date, dep_time, tzinfo=timezone.utc)
        try:
            stay = plan_stay(airport, arrival, departure)
        except ValueError as exc:
            st.error(str(exc))
            st.stop()

        fmt = "%d %b %H:%M"
        st.subheader("Result")
        m1, m2, m3 = st.columns(3)
        m1.metric("Total layover", format_duration(stay.total))
        m2.metric("☀️ Daylight", format_duration(stay.daylight))
        m3.metric("🌙 Night", format_duration(stay.night))

        st.write(
            f"Local arrival: **{stay.arrival_local.strftime(fmt)}** · "
            f"Local departure: **{stay.departure_local.strftime(fmt)}**"
        )

        rows = [
            {
                "Day": d.day.strftime("%a %d %b"),
                "Sunrise": d.sunrise.strftime("%H:%M") if d.sunrise else "—",
                "Sunset": d.sunset.strftime("%H:%M") if d.sunset else "—",
                "Daylight": format_duration(d.daylight),
                "Night": format_duration(d.night),
            }
            for d in stay.days
        ]
        st.markdown("**Day-by-day breakdown** (local time)")
        st.dataframe(pd.DataFrame(rows), hide_index=True)
        st.caption("Have a good rest! 💤")
