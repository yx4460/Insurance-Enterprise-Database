-- Part IV additional features: sample verification queries for pgAdmin.
-- IMPORTANT: run_id 3 is a sample based on the group's latest screenshot.
-- Change run IDs after checking SELECT run_id FROM regional_ml_run ORDER BY run_id DESC;
-- Quotes/notes are for county-level research only (no individual underwriting).

-- A1: Review queue: top five unreviewed counties by observed-vs-fitted gap.
SELECT p.county_fips, p.county_name,
  ROUND(p.observed_diabetes_pct::numeric, 2) AS observed_pct,
  ROUND(p.predicted_diabetes_pct::numeric, 2) AS fitted_pct,
  ROUND(ABS(p.observed_diabetes_pct - p.predicted_diabetes_pct)::numeric, 2) AS gap_pp,
  COALESCE(r.review_status, 'Pending') AS review_status
FROM regional_ml_prediction p
LEFT JOIN regional_county_review r ON r.county_fips = p.county_fips
WHERE p.run_id = 3 AND p.state_abbr = 'MS'
  AND p.observed_diabetes_pct IS NOT NULL
  AND COALESCE(r.review_status, 'Pending') <> 'Reviewed'
ORDER BY gap_pp DESC, p.county_fips LIMIT 5;

-- A2: Progress counts in Mississippi (separate status counts).
SELECT p.state_abbr, COUNT(*) AS total,
  COUNT(*) FILTER (WHERE r.review_status IS NULL OR r.review_status = 'Pending') AS pending,
  COUNT(*) FILTER (WHERE r.review_status = 'Follow-up') AS follow_up,
  COUNT(*) FILTER (WHERE r.review_status = 'Reviewed') AS reviewed
FROM regional_ml_prediction p
LEFT JOIN regional_county_review r ON r.county_fips = p.county_fips
WHERE p.run_id = 3 AND p.state_abbr = 'MS'
GROUP BY p.state_abbr;

-- B1: Adams County percentile within Mississippi, cumulative rank.
WITH ranked AS (
 SELECT county_fips, county_name, observed_diabetes_pct,
  CUME_DIST() OVER (ORDER BY observed_diabetes_pct) AS percentile
 FROM regional_ml_prediction
 WHERE run_id = 3 AND state_abbr = 'MS' AND observed_diabetes_pct IS NOT NULL
)
SELECT county_fips, county_name, observed_diabetes_pct,
 ROUND((100 * percentile)::numeric, 2) AS state_percentile
FROM ranked WHERE county_fips = '28001';

-- B2: History of model metrics, with LAG comparisons.
WITH h AS (
 SELECT run_id, record_count, mae_percentage_points, r2,
 LAG(mae_percentage_points) OVER (ORDER BY run_id) AS previous_mae,
 LAG(r2) OVER (ORDER BY run_id) AS previous_r2
 FROM regional_ml_run
)
SELECT run_id, record_count,
 ROUND(mae_percentage_points::numeric, 4) AS mae_pp,
 ROUND(r2::numeric, 4) AS r2,
 ROUND((mae_percentage_points - previous_mae)::numeric, 4) AS mae_change_pp,
 ROUND((r2 - previous_r2)::numeric, 4) AS r2_change
FROM h ORDER BY run_id DESC;

-- A3: State county average comparison for Adams.
SELECT p.county_name, p.observed_diabetes_pct AS county_pct,
 ROUND(AVG(s.observed_diabetes_pct)::numeric, 2) AS mean_pct,
 ROUND((p.observed_diabetes_pct - AVG(s.observed_diabetes_pct))::numeric, 2) AS difference_pp
FROM regional_ml_prediction p
JOIN regional_ml_prediction s ON s.run_id = p.run_id AND s.state_abbr = p.state_abbr
WHERE p.run_id = 3 AND p.county_fips = '28001'
GROUP BY p.county_name, p.observed_diabetes_pct;

-- A4: Count of counties above an exploratory cutoff (20%) for three states.
SELECT state_abbr, COUNT(*) AS counties,
 COUNT(*) FILTER (WHERE observed_diabetes_pct >= 20) AS at_least_20,
 ROUND(100.0 * COUNT(*) FILTER (WHERE observed_diabetes_pct >= 20)
       / NULLIF(COUNT(*),0), 2) AS share_pct
FROM regional_ml_prediction
WHERE run_id = 3 AND state_abbr IN ('MS','AL','LA')
 AND observed_diabetes_pct IS NOT NULL
GROUP BY state_abbr ORDER BY share_pct DESC;

-- A5: Case-insensitive note search.
SELECT p.county_fips, p.county_name, r.review_status, r.review_note
FROM regional_county_review r
JOIN regional_ml_prediction p ON p.county_fips = r.county_fips
WHERE p.run_id = 3 AND p.state_abbr = 'MS'
 AND r.review_note ILIKE '%research%'
ORDER BY p.county_name;

-- A6: Test data value changes, comparing Run 1 and Run 2.
SELECT a.state_abbr, a.county_name, a.county_fips,
 a.observed_diabetes_pct AS old_pct, b.observed_diabetes_pct AS new_pct,
 ROUND((b.observed_diabetes_pct - a.observed_diabetes_pct)::numeric, 2) AS change_pp
FROM regional_ml_prediction a
JOIN regional_ml_prediction b ON b.county_fips = a.county_fips
WHERE a.run_id = 1 AND b.run_id = 2
 AND a.observed_diabetes_pct IS DISTINCT FROM b.observed_diabetes_pct
ORDER BY a.state_abbr, a.county_fips;
