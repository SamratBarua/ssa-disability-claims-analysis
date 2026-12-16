-- SSA state disability determination workloads, FY2001-FY2010
-- Table: workload (one row per state agency per fiscal year), built by scripts/01_clean.py
-- Note: receipts and determinations are counted by the state agency (DDS) that handled the claim.

-- Q1. How much did the Great Recession push claim volume? National totals by year.
-- name: national_trend
SELECT fiscal_year,
       SUM(adult_receipts)                    AS adult_claims_received,
       SUM(child_receipts)                    AS child_claims_received,
       SUM(all_determinations)                AS decisions_made,
       SUM(all_favorable)                     AS approvals,
       ROUND(100.0 * SUM(adult_favorable) / SUM(adult_determinations), 1) AS adult_approval_pct,
       ROUND(100.0 * SUM(child_favorable) / SUM(child_determinations), 1) AS child_approval_pct,
       ROUND(1000.0 * SUM(adult_receipts) / SUM(eligible_adult_pop), 2)    AS adult_claims_per_1000
FROM workload
GROUP BY fiscal_year
ORDER BY fiscal_year;

-- Q1b. Which state agencies saw the biggest surge in adult claims, FY2007 -> FY2010?
-- name: surge_by_state
SELECT a.state, a.region,
       a.adult_receipts AS fy2007_claims,
       b.adult_receipts AS fy2010_claims,
       ROUND(100.0 * (b.adult_receipts - a.adult_receipts) / a.adult_receipts, 1) AS pct_change
FROM workload a
JOIN workload b ON b.state = a.state AND b.fiscal_year = 2010
WHERE a.fiscal_year = 2007
ORDER BY pct_change DESC;

-- Q2. Where you file matters: adult approval rate by state agency, FY2010, ranked.
-- name: approval_rank_2010
SELECT state, region, adult_determinations,
       ROUND(100.0 * adult_favorable / adult_determinations, 1) AS adult_approval_pct,
       RANK() OVER (ORDER BY 1.0 * adult_favorable / adult_determinations DESC) AS rank_high_to_low
FROM workload
WHERE fiscal_year = 2010
ORDER BY adult_approval_pct DESC;

-- Q3. Pennsylvania vs. its SSA region (Philadelphia: DC, DE, MD, PA, VA, WV) vs. the nation.
-- name: pa_vs_region_vs_nation
WITH pa AS (
  SELECT fiscal_year,
         100.0 * adult_favorable / adult_determinations AS pa_pct,
         1000.0 * adult_receipts / eligible_adult_pop   AS pa_claims_per_1000,
         100.0 * child_favorable / child_determinations AS pa_child_pct
  FROM workload WHERE state = 'PA'),
region AS (
  SELECT fiscal_year, 100.0 * SUM(adult_favorable) / SUM(adult_determinations) AS phl_pct
  FROM workload WHERE region = 'PHL' AND state <> 'PA' GROUP BY fiscal_year),
nation AS (
  SELECT fiscal_year,
         100.0 * SUM(adult_favorable) / SUM(adult_determinations) AS us_pct,
         1000.0 * SUM(adult_receipts) / SUM(eligible_adult_pop)   AS us_claims_per_1000,
         100.0 * SUM(child_favorable) / SUM(child_determinations) AS us_child_pct
  FROM workload GROUP BY fiscal_year)
SELECT pa.fiscal_year,
       ROUND(pa.pa_pct, 1)  AS pa_adult_approval_pct,
       ROUND(r.phl_pct, 1)  AS rest_of_region_adult_approval_pct,
       ROUND(n.us_pct, 1)   AS us_adult_approval_pct,
       ROUND(pa.pa_pct - n.us_pct, 1) AS pa_gap_vs_us_pts,
       ROUND(pa.pa_claims_per_1000, 2) AS pa_claims_per_1000,
       ROUND(n.us_claims_per_1000, 2)  AS us_claims_per_1000,
       ROUND(pa.pa_child_pct, 1) AS pa_child_approval_pct,
       ROUND(n.us_child_pct, 1)  AS us_child_approval_pct
FROM pa JOIN region r USING (fiscal_year) JOIN nation n USING (fiscal_year)
ORDER BY pa.fiscal_year;

-- Q3b. Ten-year change in adult approval rate by state agency (FY2001 vs FY2010).
-- name: approval_change_2001_2010
SELECT a.state,
       ROUND(100.0 * a.adult_favorable / a.adult_determinations, 1) AS fy2001_pct,
       ROUND(100.0 * b.adult_favorable / b.adult_determinations, 1) AS fy2010_pct,
       ROUND(100.0 * b.adult_favorable / b.adult_determinations
           - 100.0 * a.adult_favorable / a.adult_determinations, 1) AS change_pts
FROM workload a JOIN workload b ON b.state = a.state AND b.fiscal_year = 2010
WHERE a.fiscal_year = 2001
ORDER BY change_pts;
