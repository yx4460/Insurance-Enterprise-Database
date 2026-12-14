-- Run in pgAdmin, connected to insurance_part3.
SELECT run_id, record_count, training_count, test_count,
       mae_percentage_points, r2, trained_at
FROM regional_ml_run ORDER BY run_id DESC;

SELECT COUNT(*) AS prediction_count FROM regional_ml_prediction;

SELECT run_id, state_abbr, COUNT(*) AS county_count,
       ROUND(AVG(observed_diabetes_pct)::numeric,2) AS observed_avg,
       ROUND(AVG(predicted_diabetes_pct)::numeric,2) AS predicted_avg
FROM regional_ml_prediction
WHERE state_abbr = 'MS'
GROUP BY run_id,state_abbr ORDER BY run_id DESC;

EXPLAIN (ANALYZE, BUFFERS)
SELECT county_fips, county_name, observed_diabetes_pct, predicted_diabetes_pct
FROM regional_ml_prediction
WHERE run_id = (SELECT MAX(run_id) FROM regional_ml_run) AND state_abbr='MS'
ORDER BY county_name;
