import pandas as pd
import glob, re, datetime as dt

# 1. Open the 2025 file
f = glob.glob("data/raw/**/EDM 2025*all water*.xlsx", recursive=True)[0]

# 2. Read every sheet (header is on row 5)
sheets = pd.read_excel(f, sheet_name=None, header=5)

# 3. Throw away the "All WaSC" sheet (it repeats everything = counting twice)
sheets.pop("All WaSC")

# 4. Stack the 10 company sheets into one big table
df = pd.concat(sheets.values(), ignore_index=True)

# 5. Turn spill time into plain hours
def to_hours(x):
    if pd.isna(x):
        return None
    if isinstance(x, (pd.Timedelta, dt.timedelta)):
        return x.total_seconds() / 3600
    if isinstance(x, dt.time):
        return x.hour + x.minute / 60 + x.second / 3600
    text = str(x).replace(",", " ")
    days = 0
    m = re.match(r"\s*(\d+)\s*days?\s*(.*)", text)
    if m:
        days, text = int(m.group(1)), m.group(2)
    h, mi, s = text.strip().split(":")
    return days * 24 + int(h) + int(mi) / 60 + float(s) / 3600

df["spill_hours"] = df.iloc[:, 15].apply(to_hours)    # column P
df["spill_count"] = pd.to_numeric(df.iloc[:, 16])     # column Q

# 6. Show the totals
print("Pipes:", len(df))
print("Total spills:", int(df["spill_count"].sum()))
print("Total hours:", round(df["spill_hours"].sum()))