"""
01_download.py
Downloads every EDM Storm Overflow Annual Return (2020 onwards) plus the
Environment Agency's Long-term Trends file, then unzips each one into data/raw/.
Run from the project folder:  python scripts/01_download.py
"""
import zipfile
from pathlib import Path
from urllib.parse import quote

import requests

# ---- 1. Where the files live ------------------------------------------
BASE = "https://environment.data.gov.uk/api/file/download"
DATASET_ID = "c55e170e-3c75-49a5-8026-a961ff94c8e0"

FILES = [f"EDM_{year}_Storm_Overflow_Annual_Return.zip" for year in range(2020, 2026)]
FILES.append("EDM Storm Overflow Annual Return - Long-term Trends.zip")

# ---- 2. Where to save them ---------------------------------------------
RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

# ---- 3. Download and unzip each file -----------------------------------
for name in FILES:
    url = f"{BASE}?fileDataSetId={DATASET_ID}&fileName={quote(name)}"
    zip_path = RAW / name
    print(f"Downloading {name} ...", end=" ")

    try:
        r = requests.get(url, timeout=120)
        r.raise_for_status()
    except requests.RequestException as e:
        print(f"FAILED ({e})")
        continue

    zip_path.write_bytes(r.content)

    if not zipfile.is_zipfile(zip_path):
        print("FAILED (not a zip file - download this one by hand)")
        continue

    out_dir = RAW / zip_path.stem
    with zipfile.ZipFile(zip_path) as z:
        z.extractall(out_dir)
        print(f"OK ({len(r.content)/1e6:.1f} MB, {len(z.namelist())} files)")
        for f in z.namelist():
            print(f"    {f}")