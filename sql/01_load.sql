-- 1. Make a new database for this project
CREATE DATABASE IF NOT EXISTS storm_overflows;
USE storm_overflows;
SET GLOBAL local_infile = 1;
-- 2. Make an empty table with the same 17 columns as our file
DROP TABLE IF EXISTS edm_raw;
CREATE TABLE edm_raw (
  year               SMALLINT,
  company            VARCHAR(30),
  site_name          VARCHAR(150),
  permit_ref         VARCHAR(60),
  activity_ref       VARCHAR(80),
  spill_count        DECIMAL(10,2),
  spill_hours        DOUBLE,
  uptime_pct         DOUBLE,
  asset_type         VARCHAR(80),
  grid_ref           VARCHAR(100),
  catchment          VARCHAR(120),
  receiving_water    VARCHAR(120),
  unique_id          VARCHAR(20),
  source_sheet       VARCHAR(40),
  no_spill_data      TINYINT,
  low_uptime         TINYINT,
  possible_duplicate TINYINT
);

-- 3. Pour the CSV file into the table
-- Change this path to where edm_for_mysql.csv is on your computer (use forward slashes).
LOAD DATA LOCAL INFILE 'C:/Users/Sai Teja/OneDrive/Desktop/storm-overflow-analysis/data/processed/edm_for_mysql.csv'
INTO TABLE edm_raw
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\r\n'
IGNORE 1 LINES;

-- 4. Check: how many rows?
SELECT COUNT(*) AS rows_loaded FROM edm_raw;

-- 5. Check: totals per year
SELECT year,
       SUM(spill_count)        AS spills,
       ROUND(SUM(spill_hours)) AS hours
FROM edm_raw
GROUP BY year
ORDER BY year;