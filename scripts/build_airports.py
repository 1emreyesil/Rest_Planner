"""Build the slim airport lookup table used by the app.

Source: the "airport-codes" dataset (OurAirports data, as published on
https://datahub.io/core/airport-codes). Download the CSV and run:

    python scripts/build_airports.py airport-codes.csv data/airports.csv

Only open airports that have an IATA code are kept, along with the columns
the app needs. This shrinks the file from ~8.5 MB to well under 1 MB.
"""

import sys

import pandas as pd

KEEP_TYPES = {"large_airport", "medium_airport", "small_airport", "seaplane_base"}


def build(src: str, dst: str) -> pd.DataFrame:
    df = pd.read_csv(src, keep_default_na=False, na_values=[""])
    df = df[df["iata_code"].notna() & df["type"].isin(KEEP_TYPES)].copy()

    # The "coordinates" column is "latitude, longitude".
    latlon = df["coordinates"].str.split(",", expand=True)
    df["latitude"] = latlon[0].astype(float).round(6)
    df["longitude"] = latlon[1].astype(float).round(6)

    # When several rows share an IATA code, prefer the biggest airport.
    rank = {"large_airport": 0, "medium_airport": 1, "small_airport": 2, "seaplane_base": 3}
    df["_rank"] = df["type"].map(rank)
    df = df.sort_values(["iata_code", "_rank"]).drop_duplicates("iata_code")

    out = df[["iata_code", "name", "municipality", "iso_country", "latitude", "longitude"]]
    out.to_csv(dst, index=False)
    return out


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: python scripts/build_airports.py <source.csv> <output.csv>")
    result = build(sys.argv[1], sys.argv[2])
    print(f"Wrote {len(result)} airports to {sys.argv[2]}")
