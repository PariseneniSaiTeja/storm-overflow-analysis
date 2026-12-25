-- =====================================================================
-- 02_star_schema.sql
-- Splits edm_raw into a star schema:
--   dim_year, dim_company, dim_catchment, dim_site  (the "who/where/when")
--   fact_spill                                      (the numbers)
-- Grain of fact_spill: one storm overflow record per year.
-- =====================================================================
USE storm_overflows;
SET SQL_SAFE_UPDATES = 0;

-- ---------- 0. Give every raw row a number and a site code ----------
-- site code = company + permit + grid reference, so the same pipe
-- can be followed from year to year (2020 has no grid reference).
ALTER TABLE edm_raw ADD COLUMN row_id INT AUTO_INCREMENT PRIMARY KEY FIRST;
ALTER TABLE edm_raw ADD COLUMN site_code VARCHAR(250);
UPDATE edm_raw
SET site_code = CONCAT_WS('|',
        company,
        UPPER(REPLACE(COALESCE(permit_ref, site_name, 'UNKNOWN'), ' ', '')),
        UPPER(REPLACE(COALESCE(grid_ref, 'NOGRID'), ' ', '')));

-- ---------- 1. Clear out old tables (facts first) ----------
DROP TABLE IF EXISTS fact_spill;
DROP TABLE IF EXISTS dim_site;
DROP TABLE IF EXISTS dim_catchment;
DROP TABLE IF EXISTS dim_company;
DROP TABLE IF EXISTS dim_year;

-- ---------- 2. dim_year: one row per year + the official EA totals ----------
CREATE TABLE dim_year (
  year       SMALLINT PRIMARY KEY,
  ea_spills  INT,
  ea_hours   INT
);
INSERT INTO dim_year VALUES
  (2020, 403171, 3101150), (2021, 372533, 2667452), (2022, 301091, 1754921),
  (2023, 464056, 3606170), (2024, 450398, 3614428), (2025, 292119, 1878240);

-- ---------- 3. dim_company: the 10 water companies ----------
CREATE TABLE dim_company (
  company_key   INT AUTO_INCREMENT PRIMARY KEY,
  company_name  VARCHAR(30) UNIQUE
);
INSERT INTO dim_company (company_name)
SELECT DISTINCT company FROM edm_raw ORDER BY company;

-- ---------- 4. dim_catchment: river areas ----------
CREATE TABLE dim_catchment (
  catchment_key   INT AUTO_INCREMENT PRIMARY KEY,
  catchment_name  VARCHAR(120) UNIQUE
);
INSERT INTO dim_catchment (catchment_name)
SELECT DISTINCT catchment FROM edm_raw
WHERE catchment IS NOT NULL ORDER BY catchment;

-- ---------- 5. dim_site: one row per pipe, latest details ----------
CREATE TABLE dim_site (
  site_key         INT AUTO_INCREMENT PRIMARY KEY,
  site_code        VARCHAR(250) UNIQUE,
  company_key      INT,
  site_name        VARCHAR(150),
  permit_ref       VARCHAR(60),
  grid_ref         VARCHAR(100),
  asset_type       VARCHAR(80),
  receiving_water  VARCHAR(120),
  first_year       SMALLINT,
  last_year        SMALLINT,
  FOREIGN KEY (company_key) REFERENCES dim_company(company_key)
);
INSERT INTO dim_site (site_code, company_key, site_name, permit_ref, grid_ref,
                      asset_type, receiving_water, first_year, last_year)
SELECT r.site_code, c.company_key, r.site_name, r.permit_ref, r.grid_ref,
       r.asset_type, r.receiving_water, r.first_year, r.last_year
FROM (SELECT *,
             ROW_NUMBER() OVER (PARTITION BY site_code ORDER BY year DESC, row_id) AS rn,
             MIN(year)    OVER (PARTITION BY site_code) AS first_year,
             MAX(year)    OVER (PARTITION BY site_code) AS last_year
      FROM edm_raw) r
JOIN dim_company c ON c.company_name = r.company
WHERE r.rn = 1;

-- ---------- 6. fact_spill: the numbers, linked to every dimension ----------
CREATE TABLE fact_spill (
  row_id              INT PRIMARY KEY,
  year                SMALLINT,
  company_key         INT,
  site_key            INT,
  catchment_key       INT,
  spill_count         DECIMAL(10,2),
  spill_hours         DOUBLE,
  uptime_pct          DOUBLE,
  no_spill_data       TINYINT,
  low_uptime          TINYINT,
  possible_duplicate  TINYINT,
  FOREIGN KEY (year)          REFERENCES dim_year(year),
  FOREIGN KEY (company_key)   REFERENCES dim_company(company_key),
  FOREIGN KEY (site_key)      REFERENCES dim_site(site_key),
  FOREIGN KEY (catchment_key) REFERENCES dim_catchment(catchment_key)
);
INSERT INTO fact_spill
SELECT r.row_id, r.year, c.company_key, s.site_key, ct.catchment_key,
       r.spill_count, r.spill_hours, r.uptime_pct,
       r.no_spill_data, r.low_uptime, r.possible_duplicate
FROM edm_raw r
JOIN dim_company c       ON c.company_name   = r.company
JOIN dim_site s          ON s.site_code      = r.site_code
LEFT JOIN dim_catchment ct ON ct.catchment_name = r.catchment;

-- ---------- 7. Checks ----------
-- C1: how many rows in each table?
SELECT 'dim_year' AS tbl, COUNT(*) AS n FROM dim_year
UNION ALL SELECT 'dim_company',   COUNT(*) FROM dim_company
UNION ALL SELECT 'dim_catchment', COUNT(*) FROM dim_catchment
UNION ALL SELECT 'dim_site',      COUNT(*) FROM dim_site
UNION ALL SELECT 'fact_spill',    COUNT(*) FROM fact_spill
UNION ALL SELECT 'edm_raw',       COUNT(*) FROM edm_raw;

-- C2: fact totals vs official EA totals (difference should be ~0)
SELECT f.year,
       SUM(f.spill_count)                          AS my_spills,
       y.ea_spills,
       ROUND(SUM(f.spill_count) - y.ea_spills)     AS spill_diff,
       ROUND(SUM(f.spill_hours))                   AS my_hours,
       y.ea_hours
FROM fact_spill f
JOIN dim_year y ON y.year = f.year
GROUP BY f.year, y.ea_spills, y.ea_hours
ORDER BY f.year;