# England Storm Overflow Spills Analysis (2020–2025)

An end-to-end data analyst project on the Environment Agency's storm overflow data: Python for download and cleaning, MySQL for a star schema and analysis, and a 5-page Power BI dashboard.

**Business question:** Which water companies and areas have the worst and fastest-worsening spills, where should investment go first, and which spill figures can't be trusted because of poor monitor uptime?

![Overview page](docs/images/01_overview.png)

---

## Key findings (from the queries in `sql/03_analysis.sql`)

- **A few pipes cause most of the problem.** In 2025 the worst 10% of overflows (1,423 pipes) caused **64.5%** of all spill hours. The best half caused just 1.7%.
- **South West Water is the worst performer.** In 2025 it had the most spill hours (**407,006**) and the most spills per overflow (**34.0**, against 20.5 for England).
- **Spills fell sharply in 2025, but not everywhere.** England's spill hours fell **48.0%** from 2024. South West Water fell only 25.2% and United Utilities 27.4%; Anglian fell 76.4%.
- **Nine pipes were in England's worst 100 every year from 2021 to 2025.** Six belong to South West Water. The top three by hours were Stoke Hill WWTW, Moretonhampstead WWTW and Howdon STW.
- **Some figures can't be fully trusted.** In 2025, 7.3% of overflows had a monitor working less than 90% of the year, highest at Northumbrian Water (12.9%) and Southern Water (11.8%).

The full write-up for decision-makers is in [docs/director_briefing.md](docs/director_briefing.md).

---

## Dashboard (Power BI, 5 pages)

| Page | What it shows |
|---|---|
| Overview | Headline KPIs for the chosen year and the 2020–2025 trend |
| Companies | League table: spill hours, spills per overflow, year-on-year change, rank |
| Map | Heat map of overflow locations |
| Reliability | Share of overflows with poor monitor uptime, by company |
| Priority Sites | Repeat offenders: pipes in England's worst 100 in several years |

![Companies page](docs/images/02_companies.png)
![Map page](docs/images/03_map.png)
![Reliability page](docs/images/04_reliability.png)
![Priority Sites page](docs/images/05_priority_sites.png)

The report file is `powerbi/storm_overflows.pbix`. Main DAX measures: Total Spills, Total Spill Hours, Spills per Overflow, % Low Uptime, Spill Hours YoY %, Company Rank (Hours), Years in Top 100.

---

## Data

- **Source:** Environment Agency, Event Duration Monitoring (EDM) storm overflow annual returns, 2020–2025 ([environment.data.gov.uk](https://environment.data.gov.uk/)).
- **Size:** 84,461 overflow-year rows, 10 water and sewerage companies, about 14,300 overflows a year.
- Raw data is not stored in this repo. `scripts/01_download.py` downloads it.

## Data quality checks

Full log: [docs/data_quality_log.md](docs/data_quality_log.md)

- Yearly totals **match the Environment Agency's published figures exactly for 2022–2025**; 2021 is 8 spills lower and 2020 is 20 spills higher (both under 0.01%).
- Removed 495 Southern Water "emergency overflows" from 2020 (not storm overflows).
- Put monitor uptime on one 0–100% scale (27,627 rows were recorded as 0–1).
- Flagged, but kept, 10,857 low-uptime rows, 4,595 rows with no spill count and 318 possible duplicates.

## Limitations

- 2020 files have no grid references, so 2020 pipes can't be linked to later years.
- Pipes are matched across years by company, permit and grid reference, so "nine repeat offenders" is a minimum.
- No rainfall data: year-on-year changes mix weather and performance.

---

## Project structure

```
storm-overflow-analysis/
├── scripts/            Python: download, inspect, combine, clean, export
│   ├── 01_download.py
│   ├── 02_inspect.py
│   ├── 03_read_2025.py
│   ├── 04_combine_all_years.py
│   ├── 05_quality_checks.py
│   ├── 06_export_for_mysql.py
│   └── 07_export_for_powerbi.py
├── sql/                MySQL: load, star schema, analysis queries
│   ├── 01_load.sql
│   ├── 02_star_schema.sql
│   └── 03_analysis.sql
├── powerbi/            storm_overflows.pbix and the colour theme
├── docs/               director briefing, data quality log, dashboard images
├── requirements.txt
└── README.md
```

## How to run it

1. `python -m venv .venv` then activate it, and `pip install -r requirements.txt`
2. Run the scripts in order: `python scripts/01_download.py` to `python scripts/06_export_for_mysql.py`
3. In MySQL Workbench, run `sql/01_load.sql` (change the file path inside), then `02_star_schema.sql`, then `03_analysis.sql`
4. `python scripts/07_export_for_powerbi.py` (asks for your MySQL password; it is never saved)
5. Open `powerbi/storm_overflows.pbix` and refresh

## Tools

Python (pandas, openpyxl, pyproj, SQLAlchemy) · MySQL 8 (star schema, views, CTEs, window functions) · Power BI (DAX, slicers, maps)

---

*Saiteja Pariseneni · [LinkedIn](https://www.linkedin.com/in/pariseneni-saiteja-4542ab244) · [GitHub](https://github.com/PariseneniSaiTeja)*
