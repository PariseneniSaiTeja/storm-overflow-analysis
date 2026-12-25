"""
07_export_for_powerbi.py
Copies the star schema tables from MySQL into CSV files for Power BI,
and turns each pipe's grid reference (e.g. TQ1390095400) into latitude
and longitude so Power BI can put it on a map.
"""
import re
from getpass import getpass
from pathlib import Path

import pandas as pd
from pyproj import Transformer
from sqlalchemy import create_engine

OUT = Path("powerbi/data")
OUT.mkdir(parents=True, exist_ok=True)

# ---------- 1. Connect to MySQL (password is asked, never saved) ----------
password = getpass("MySQL root password: ")
engine = create_engine(f"mysql+pymysql://root:{password}@localhost:3306/storm_overflows")

# ---------- 2. Grid reference -> latitude / longitude ----------
to_latlon = Transformer.from_crs("EPSG:27700", "EPSG:4326", always_xy=True)

def grid_to_latlon(ref):
    if not isinstance(ref, str):
        return None, None
    text = ref.upper().replace(" ", "")
    m = re.search(r"([A-HJ-Z]{2})(\d{4,10})", text)      # first grid ref only
    if not m or len(m.group(2)) % 2:
        return None, None
    letters, digits = m.groups()
    l1, l2 = (ord(c) - 65 for c in letters)
    l1 -= l1 > 7                                          # the grid skips the letter I
    l2 -= l2 > 7
    e100 = ((l1 - 2) % 5) * 5 + (l2 % 5)
    n100 = (19 - (l1 // 5) * 5) - (l2 // 5)
    half = len(digits) // 2
    easting = e100 * 100000 + int(digits[:half].ljust(5, "0"))
    northing = n100 * 100000 + int(digits[half:].ljust(5, "0"))
    lon, lat = to_latlon.transform(easting, northing)
    return round(lat, 6), round(lon, 6)

# ---------- 3. Export each table ----------
for table in ["dim_year", "dim_company", "dim_catchment", "dim_site", "fact_spill"]:
    df = pd.read_sql(f"SELECT * FROM {table}", engine)
    if table == "dim_site":
        df["latitude"], df["longitude"] = zip(*df["grid_ref"].map(grid_to_latlon))
        print(f"   sites with map position: {df['latitude'].notna().mean():.0%}")
    df.to_csv(OUT / f"{table}.csv", index=False)
    print(f"Saved {table}.csv  ({len(df):,} rows)")