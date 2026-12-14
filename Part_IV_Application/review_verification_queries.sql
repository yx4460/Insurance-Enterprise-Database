-- Run after saving a county review in Streamlit.
SELECT county_fips, review_status, review_note, updated_at
FROM regional_county_review ORDER BY updated_at DESC LIMIT 10;

SELECT p.state_abbr, p.county_name, p.predicted_diabetes_pct,
       r.review_status, r.review_note
FROM regional_ml_prediction p
LEFT JOIN regional_county_review r ON r.county_fips = p.county_fips
WHERE p.run_id = (SELECT MAX(run_id) FROM regional_ml_run)
  AND p.state_abbr = 'MS'
ORDER BY p.county_name LIMIT 20;

EXPLAIN (ANALYZE, BUFFERS)
SELECT county_fips, review_note, review_status
FROM regional_county_review WHERE county_fips = '28001';
