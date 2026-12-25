# Data quality log

## Issues found and what I did

- Southern Water 2020 listed 495 emergency overflows (531 spills). These are not storm overflows, so removed.
- Uptime was written as a fraction (0-1) for 27627 rows; converted to 0-100%.
- 7 rows had uptime above 100%; capped at 100%.
- Impossible values (negative, or more hours than a year has): 0 rows.
- Pipes with no spill count: 4595 rows (kept, flagged).
- Counters working under 90% of the year: 10857 rows (kept, flagged as less reliable).
- Rows that look identical to another row: 318 (kept, flagged; the Environment Agency's totals include them).

## Reconciliation to Environment Agency totals

|   year |   my_spills |    my_hours |   ea_spills |    ea_hours |   spill_diff_% |   hours_diff_% |
|-------:|------------:|------------:|------------:|------------:|---------------:|---------------:|
|   2020 |      403191 | 3.10103e+06 |      403171 | 3.10115e+06 |              0 |             -0 |
|   2021 |      372525 | 2.66744e+06 |      372533 | 2.66745e+06 |             -0 |             -0 |
|   2022 |      301091 | 1.75492e+06 |      301091 | 1.75492e+06 |              0 |              0 |
|   2023 |      464056 | 3.60617e+06 |      464056 | 3.60617e+06 |              0 |             -0 |
|   2024 |      450398 | 3.61443e+06 |      450398 | 3.61443e+06 |              0 |              0 |
|   2025 |      292119 | 1.87824e+06 |      292119 | 1.87824e+06 |              0 |              0 |