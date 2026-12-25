import pandas as pd

df = pd.read_csv("data/processed/edm_clean.csv", low_memory=False)

# 1. Remove line breaks hidden inside some text cells (they would break the MySQL load)
for c in df.columns:
    if pd.api.types.is_string_dtype(df[c]):
        df[c] = df[c].str.replace(r"[\r\n]+", " ", regex=True).str.strip()

# 2. True/False -> 1/0 (MySQL likes numbers for yes/no)
for c in ["no_spill_data", "low_uptime", "possible_duplicate"]:
    df[c] = df[c].astype(int)

# 3. Save. Empty cells are written as \N, which MySQL reads as NULL (empty)
df.to_csv("data/processed/edm_for_mysql.csv", index=False, na_rep="\\N")
print("Saved data/processed/edm_for_mysql.csv  rows:", len(df))