import pandas as pd
import glob, re, datetime as dt

# ---------- helper 1: turn any spill-time format into hours ----------
def to_hours(x):
    if pd.isna(x):
        return None
    if isinstance(x, (pd.Timedelta, dt.timedelta)):
        return x.total_seconds() / 3600
    if isinstance(x, dt.time):
        return x.hour + x.minute / 60 + x.second / 3600
    if isinstance(x, (int, float)):
        return float(x)                      # 2020-2023: already hours
    text = str(x).replace(",", " ").strip()
    if ":" not in text:
        return pd.to_numeric(text, errors="coerce")
    days = 0
    m = re.match(r"(\d+)\s*days?\s*(.*)", text)
    if m:
        days, text = int(m.group(1)), m.group(2)
    h, mi, s = text.strip().split(":")
    return days * 24 + int(h) + int(mi) / 60 + float(s) / 3600

# ---------- helper 2: find a column by words in its name ----------
def find_col(cols, *words, avoid=()):
    for c in cols:
        name = " ".join(str(c).lower().split())
        if all(w in name for w in words) and not any(a in name for a in avoid):
            return c
    return None

# ---------- helper 3: one standard name per company ----------
COMPANIES = ["Anglian", "Welsh", "Northumbrian", "Severn Trent", "South West",
             "Southern", "Thames", "United Utilities", "Wessex", "Yorkshire"]
def clean_company(text):
    text = str(text).lower()
    if "dwr" in text or "dcww" in text or "welsh" in text:
        return "Welsh Water"
    for c in COMPANIES:
        if c.lower() in text:
            return c + ("" if c in ("Severn Trent", "United Utilities") else " Water")
    return None

# ---------- read one sheet ----------
def read_sheet(path, sheet, year):
    raw = pd.read_excel(path, sheet_name=sheet, header=None)
    # the header row is the first row that says "Water Company Name"
    hdr = raw.index[raw.apply(lambda r: r.astype(str).str.contains("Water Company Name").any(), axis=1)][0]
    df = raw.iloc[hdr + 1:].copy()
    df.columns = raw.iloc[hdr]
    cols = df.columns

    out = pd.DataFrame({
        "year":            year,
        "company":         df[find_col(cols, "water company name")].map(clean_company),
        "site_name":       df[find_col(cols, "site name", avoid=("operational",))],
        "permit_ref":      df[find_col(cols, "permit", avoid=("supplementary", "national database"))],
        "activity_ref":    df[find_col(cols, "activity reference")],
        "spill_count":     pd.to_numeric(df[find_col(cols, "counted spills")], errors="coerce"),
        "spill_hours":     df[find_col(cols, "total duration")].map(to_hours),
        "uptime_pct":      pd.to_numeric(df[find_col(cols, "% of reporting period")], errors="coerce"),
    })
    # columns that only exist from 2021
    for new, words in {"asset_type": ("asset type",), "grid_ref": ("ngr",),
                       "catchment": ("catchment name",), "receiving_water": ("receiving water",),
                       "unique_id": ("unique id",)}.items():
        c = find_col(cols, *words, avoid=("old format",))
        out[new] = df[c].values if c is not None else None
    out["source_sheet"] = sheet
    # keep every row that belongs to a water company (drops blank and note rows)
    return out[out["company"].notna()]

# ---------- read every year ----------
frames = []
for year in range(2020, 2026):
    files = [f for f in glob.glob(f"data/raw/EDM_{year}*/**/*.xlsx", recursive=True)
             if "summary" not in f.lower()]
    for f in files:
        for sheet in pd.ExcelFile(f).sheet_names:
            if sheet == "All WaSC":          # 2025 repeat sheet - skip
                continue
            frames.append(read_sheet(f, sheet, year))

data = pd.concat(frames, ignore_index=True)
data.to_csv("data/processed/edm_all_years.csv", index=False)

# ---------- check totals per year ----------
check = data.groupby("year").agg(pipes=("site_name", "size"),
                                 spills=("spill_count", "sum"),
                                 hours=("spill_hours", "sum")).round(0)
print(check.to_string())
print("\nCompanies per year:")
print(data.groupby("year")["company"].nunique().to_string())
print("\nSaved data/processed/edm_all_years.csv  rows:", len(data))