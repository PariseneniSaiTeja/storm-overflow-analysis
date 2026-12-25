USE storm_overflows;

-- A "view" = a saved query we can reuse, like a saved Excel filter
CREATE OR REPLACE VIEW vw_company_year AS
SELECT f.year,
       c.company_name,
       COUNT(*)                                        AS overflows,
       SUM(f.no_spill_data = 0)                        AS overflows_with_data,
       SUM(f.spill_count)                              AS spills,
       ROUND(SUM(f.spill_hours))                       AS spill_hours,
       ROUND(SUM(f.spill_count) / SUM(f.no_spill_data = 0), 1) AS spills_per_overflow,
       ROUND(100 * AVG(f.low_uptime), 1)               AS pct_low_uptime
FROM fact_spill f
JOIN dim_company c ON c.company_key = f.company_key
GROUP BY f.year, c.company_name;

-- League table for 2025, worst first
SELECT RANK() OVER (ORDER BY spill_hours DESC) AS rank_hours,
       company_name, overflows, spills, spill_hours, spills_per_overflow, pct_low_uptime
FROM vw_company_year
WHERE year = 2025
ORDER BY spill_hours DESC;







WITH cy AS (
  SELECT company_name,
         SUM(CASE WHEN year = 2024 THEN spill_hours END) AS hours_2024,
         SUM(CASE WHEN year = 2025 THEN spill_hours END) AS hours_2025
  FROM vw_company_year
  GROUP BY company_name
),
eng AS (
  SELECT SUM(hours_2024) AS h24, SUM(hours_2025) AS h25 FROM cy
)
SELECT cy.company_name,
       cy.hours_2024,
       cy.hours_2025,
       ROUND(100 * (cy.hours_2025 - cy.hours_2024) / cy.hours_2024, 1) AS change_pct,
       ROUND(100 * (eng.h25 - eng.h24) / eng.h24, 1)                   AS england_change_pct,
       ROUND(100 * (cy.hours_2025 - cy.hours_2024) / cy.hours_2024
           - 100 * (eng.h25 - eng.h24) / eng.h24, 1)                   AS vs_england_pts
FROM cy CROSS JOIN eng
ORDER BY vs_england_pts DESC;


WITH ranked AS (
  SELECT spill_hours,
         ROW_NUMBER() OVER (ORDER BY spill_hours DESC) AS rn,
         COUNT(*)     OVER ()                          AS n,
         SUM(spill_hours) OVER ()                      AS total_hours
  FROM fact_spill
  WHERE year = 2025 AND spill_hours IS NOT NULL
)
SELECT CASE WHEN rn <= n * 0.01 THEN '1. Worst 1%'
            WHEN rn <= n * 0.10 THEN '2. Next 9% (to 10%)'
            WHEN rn <= n * 0.50 THEN '3. Next 40% (to 50%)'
            ELSE                     '4. Best 50%' END        AS pipe_group,
       COUNT(*)                                              AS pipes,
       ROUND(SUM(spill_hours))                               AS hours,
       ROUND(100 * SUM(spill_hours) / MAX(total_hours), 1)   AS pct_of_all_hours
FROM ranked
GROUP BY pipe_group
ORDER BY pipe_group;


WITH site_year AS (
  SELECT site_key, year, SUM(spill_hours) AS hours
  FROM fact_spill
  WHERE year BETWEEN 2021 AND 2025 AND spill_hours IS NOT NULL
  GROUP BY site_key, year
),
ranked AS (
  SELECT site_key, year, hours,
         RANK() OVER (PARTITION BY year ORDER BY hours DESC) AS rank_in_year
  FROM site_year
)
SELECT s.site_name,
       c.company_name,
       s.receiving_water,
       COUNT(*)                   AS years_in_top_100,
       ROUND(SUM(r.hours))        AS total_hours_2021_25,
       MIN(r.rank_in_year)        AS best_rank,
       MAX(r.rank_in_year)        AS worst_rank
FROM ranked r
JOIN dim_site s    ON s.site_key = r.site_key
JOIN dim_company c ON c.company_key = s.company_key
WHERE r.rank_in_year <= 100
GROUP BY s.site_key, s.site_name, c.company_name, s.receiving_water
HAVING COUNT(*) = 5
ORDER BY total_hours_2021_25 DESC;