# Storm overflow spills in England, 2020–2025: director briefing

**Prepared by:** Saiteja Pariseneni | **Data:** Environment Agency Event Duration Monitoring (EDM) annual returns, 2020–2025 | **Scope:** 10 water and sewerage companies, about 14,300 monitored storm overflows a year

---

## The question

Which companies and areas have the worst and fastest-worsening spills, where should investment go first, and which spill figures can't be trusted because the monitors weren't working?

## Key findings

**1. A small number of pipes cause most of the problem.**
In 2025, the worst 10% of overflows (1,423 pipes) caused **64.5% of all spill hours**. The worst 1% (142 pipes) caused 16.6% on their own. The best half of all overflows caused just 1.7%.

**2. South West Water is the worst performer, both in total and per pipe.**
In 2025 South West Water had the most spill hours of any company (**407,006 hours**) and the highest spills per overflow (**34.0**, against 20.5 for England). United Utilities was second on hours (327,453) and had the most individual spills (60,843). Anglian Water had the lowest spills per overflow (12.1).

**3. Spills fell sharply in 2025, but some companies improved much less than others.**
Across England, spill hours fell **48.0%** from 2024 to 2025 (3.61m to 1.88m hours) and spills fell 35.1%. South West Water fell only 25.2% and United Utilities only 27.4%, while Anglian fell 76.4% and Thames 63.8%. Rainfall is not in this dataset, so these swings should not be read as performance change alone. Totals have moved a lot from year to year (1.75m hours in 2022, then 3.61m in 2023 and 2024).

**4. Nine pipes were among England's worst 100 in every year from 2021 to 2025.**
Six of the nine belong to South West Water. The three with the most spill hours over 2021–2025 were **Stoke Hill WWTW** (South West Water, 24,230 hours), **Moretonhampstead WWTW** (South West Water, 22,428) and **Howdon STW** (Northumbrian Water, 19,382). The others are Dunsford WWTW, Delabole WWTW, Metherell WWTW and Chacewater STW (all South West Water), and Bromborough WwTW and Gleaston Castle CSO (United Utilities).

**5. About 1 in 14 spill figures in 2025 may be undercounted.**
In 2025, **7.3%** of overflows had a monitor that worked for less than 90% of the year, so their spill counts may miss spills. This was highest at **Northumbrian Water (12.9%)** and **Southern Water (11.8%)**, and lowest at Wessex Water (2.5%). Even one of the nine repeat offenders, Moretonhampstead WWTW, had a low-uptime monitor in 2025, so its 2025 figure may understate the problem.

---

## Recommendations

1. **Start investment with the nine repeat-offender pipes.** They were in England's worst 100 every year for five years, so this is a lasting problem, not a one-off bad year. Six are South West Water sites.
2. **Focus spending on the worst 10% of overflows.** In 2025 these 1,423 pipes caused nearly two-thirds of all spill hours, so targeting them goes much further than spreading money evenly across all 14,300.
3. **Fix the monitors before judging performance.** Prioritise repairing low-uptime monitors at Northumbrian and Southern Water, and at any priority site whose monitor was down, so next year's figures can be trusted.

---

## How reliable is this analysis?

**What was checked:**
- Every year's totals match the Environment Agency's published figures exactly for 2022–2025. 2021 is 8 spills lower and 2020 is 20 spills higher (Wessex Water); both differences are under 0.01%.
- 495 Southern Water "emergency overflows" in the 2020 file were removed because they are not storm overflows.
- Monitor uptime was recorded as 0–1 for some companies and 0–100 for others, so it was put on one scale.
- 318 rows that look like duplicates were flagged but kept, because the Environment Agency's own totals include them.

**Limitations:**
- **2020 cannot be linked to later years.** The 2020 files have no grid references, so the same pipe can't be matched across 2020 and 2021. The repeat-offender count covers 2021–2025 only.
- **Pipes are matched across years by company, permit reference and grid reference.** If any of these changed, one pipe is treated as two, so "nine repeat offenders" is a minimum.
- **No rainfall data.** Year-on-year changes mix weather and performance; this analysis does not separate them.
- **Spill counts follow the Environment Agency's counting rules,** and hours are reported durations, not measured volumes of sewage.

---

*Method: Python (download, cleaning, checks), MySQL (star schema and analysis queries), Power BI (5-page dashboard). Every number above comes from a query run on the downloaded data; the SQL is in `sql/03_analysis.sql`.*
