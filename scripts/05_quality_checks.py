import pandas as pd

df = pd.read_csv("data/processed/edm_all_years.csv", low_memory=False)
log = []   # every problem we find goes here

# ---------- FIX 1: Southern Water 2020 included emergency overflows ----------
emerg = (df["year"] == 2020) & (df["company"] == "Southern Water") & (df["activity_ref"] == "Emergency")
log.append(f"Southern Water 2020 listed {emerg.sum()} emergency overflows "
           f"({int(df.loc[emerg, 'spill_count'].sum())} spills). These are not storm overflows, so removed.")
df = df[~emerg]

# ---------- FIX 2: uptime written as 0-1 in some years, 0-100 in others ----------
top = df.groupby(["year", "company"])["uptime_pct"].transform("max")
fraction = top <= 1.0
df.loc[fraction, "uptime_pct"] = df.loc[fraction, "uptime_pct"] * 100
log.append(f"Uptime was written as a fraction (0-1) for {fraction.sum()} rows; converted to 0-100%.")
over = df["uptime_pct"] > 100
log.append(f"{over.sum()} rows had uptime above 100%; capped at 100%.")
df.loc[over, "uptime_pct"] = 100

# ---------- CHECK 3: impossible values ----------
bad = (df["spill_count"] < 0) | (df["spill_hours"] < 0) | (df["spill_hours"] > 8784)
log.append(f"Impossible values (negative, or more hours than a year has): {bad.sum()} rows.")

# ---------- CHECK 4: missing spill data ----------
df["no_spill_data"] = df["spill_count"].isna()
log.append(f"Pipes with no spill count: {df['no_spill_data'].sum()} rows (kept, flagged).")

# ---------- CHECK 5: broken counters (uptime under 90%) ----------
df["low_uptime"] = df["uptime_pct"] < 90
log.append(f"Counters working under 90% of the year: {df['low_uptime'].sum()} rows (kept, flagged as less reliable).")

# ---------- CHECK 6: exact duplicate rows ----------
keys = ["year", "company", "site_name", "permit_ref", "activity_ref", "spill_count", "spill_hours", "uptime_pct"]
df["possible_duplicate"] = df.duplicated(keys, keep=False) & df["site_name"].notna()
log.append(f"Rows that look identical to another row: {df['possible_duplicate'].sum()} (kept, flagged; "
           f"the Environment Agency's totals include them).")

# ---------- CHECK 7: reconcile totals to the Environment Agency ----------
ea = pd.DataFrame({
    "year":     [2020, 2021, 2022, 2023, 2024, 2025],
    "ea_spills": [403171, 372533, 301091, 464056, 450398, 292119],
    "ea_hours":  [3101150, 2667452, 1754921, 3606170, 3614428, 1878240],
})
mine = df.groupby("year").agg(my_spills=("spill_count", "sum"), my_hours=("spill_hours", "sum")).reset_index()
rec = mine.merge(ea, on="year")
rec["spill_diff_%"] = ((rec["my_spills"] / rec["ea_spills"] - 1) * 100).round(2)
rec["hours_diff_%"] = ((rec["my_hours"] / rec["ea_hours"] - 1) * 100).round(2)
rec[["my_spills", "my_hours"]] = rec[["my_spills", "my_hours"]].round(0)

# ---------- save ----------
df.to_csv("data/processed/edm_clean.csv", index=False)
with open("docs/data_quality_log.md", "w", encoding="utf-8") as f:
    f.write("# Data quality log\n\n## Issues found and what I did\n\n")
    f.writelines(f"- {line}\n" for line in log)
    f.write("\n## Reconciliation to Environment Agency totals\n\n")
    f.write(rec.to_markdown(index=False))

print("\n".join(log))
print("\n", rec.to_string(index=False))
print("\nSaved data/processed/edm_clean.csv and docs/data_quality_log.md")