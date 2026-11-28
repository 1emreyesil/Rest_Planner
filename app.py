"""Streamlit UI for Rest Planner.

Run with:  streamlit run app.py
"""

from datetime import datetime, time, timezone

import pandas as pd
import streamlit as st

from rest_planner import find_airport, format_duration, load_airports, plan_stay

st.set_page_config(page_title="Rest Planner – Yatı Süresi", page_icon="🛬")


@st.cache_data
def airports() -> pd.DataFrame:
    return load_airports()


st.title("🛬 Rest Planner")
st.caption(
    "Varış ve dönüş saatlerini **UTC (GMT+0)** olarak gir; yatı süreni, "
    "yerel saatleri ve bunun ne kadarının gündüz / gece olduğunu hesaplayalım."
)

code = st.text_input("Havalimanı IATA kodu", placeholder="örn. JFK, NRT, CDG", max_chars=3)
airport = find_airport(airports(), code) if code else None

if code and airport is None:
    st.error(f"“{code.upper()}” için havalimanı bulunamadı. Geçerli bir 3 harfli IATA kodu gir.")

if airport:
    location = ", ".join(p for p in (airport.city, airport.country) if p)
    st.success(f"**{airport.name}** — {location}  \nSaat dilimi: `{airport.timezone_name}`")

    today = datetime.now(timezone.utc).date()
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Varış (UTC)**")
        arr_date = st.date_input("Tarih", value=today, key="arr_date")
        arr_time = st.time_input("Saat", value=time(12, 0), step=300, key="arr_time")
    with col2:
        st.markdown("**Dönüş (UTC)**")
        dep_date = st.date_input("Tarih", value=today, key="dep_date")
        dep_time = st.time_input("Saat", value=time(23, 0), step=300, key="dep_time")

    if st.button("Hesapla ✈️", type="primary"):
        arrival = datetime.combine(arr_date, arr_time, tzinfo=timezone.utc)
        departure = datetime.combine(dep_date, dep_time, tzinfo=timezone.utc)
        try:
            stay = plan_stay(airport, arrival, departure)
        except ValueError as exc:
            st.error(str(exc))
            st.stop()

        fmt = "%d %b %H:%M"
        st.subheader("Sonuç")
        m1, m2, m3 = st.columns(3)
        m1.metric("Toplam yatı", format_duration(stay.total))
        m2.metric("☀️ Gündüz", format_duration(stay.daylight))
        m3.metric("🌙 Gece", format_duration(stay.night))

        st.write(
            f"Yerel varış: **{stay.arrival_local.strftime(fmt)}** · "
            f"Yerel dönüş: **{stay.departure_local.strftime(fmt)}**"
        )

        rows = [
            {
                "Gün": d.day.strftime("%a %d %b"),
                "Gün doğumu": d.sunrise.strftime("%H:%M") if d.sunrise else "—",
                "Gün batımı": d.sunset.strftime("%H:%M") if d.sunset else "—",
                "Gündüz": format_duration(d.daylight),
                "Gece": format_duration(d.night),
            }
            for d in stay.days
        ]
        st.markdown("**Günlük döküm** (yerel saat)")
        st.dataframe(pd.DataFrame(rows), hide_index=True)
        st.caption("İyi dinlenmeler! 💤")
