# CSCI-GA.2433 Project Part IV — Insurance Regional Health Analytics

A demonstration workflow using public CDC PLACES 2025 county-level data. It trains a Random Forest, detects source-file updates using SHA-256, writes run metadata and county predictions to a local PostgreSQL database, and displays results in Streamlit.

## Mac setup

1. Ensure PostgreSQL 17 is running, and `insurance_part3` exists (created in Part III).
2. Open Terminal in this folder.
3. Create a virtual environment and install packages:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   ```
4. Set the connection URL for your own local database; replace YOUR_PASSWORD with your actual PostgreSQL password. **Do not paste this password into screenshots or GitHub**.

   ```bash
   export DATABASE_URL='postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/insurance_part3'
   ```

   If your password contains special characters such as `@`, use URL-encoding or configure the URL with a dedicated environment mechanism.
5. Run:

   ```bash
   streamlit run app.py
   ```

   If the UI does not open automatically, visit `http://localhost:8501`.

## Verification

- The first run creates tables `regional_ml_run` and `regional_ml_prediction` **inside the existing `insurance_part3` database**, trains the model, and saves regional records.
- The next Streamlit rerun recognizes the same CSV checksum and **does not retrain**.
- Replace `data/cdc_places_2025.csv` with a revised compatible CSV and rerun to trigger the new model and database snapshot. Keep original backup for restoration.
- In pgAdmin, run:

  ```sql
  SELECT run_id, record_count, mae_percentage_points, r2, trained_at
  FROM regional_ml_run ORDER BY run_id DESC;

  SELECT COUNT(*) FROM regional_ml_prediction;
  ```

- Screenshots: running Streamlit page, latest pgAdmin query output, and a changed-source demonstration if performed.

## Scope and limitations

- This app extends the earlier 30-table *design* with two application output tables; it does **not** assert all 30 core tables are populated or implement quotes/policy issuance.
- Model performance is evaluated on a random county holdout; fitted values in the interface are **in-sample refits** for the selected release, not individual forecasts or causal findings.
- File-update checks run when Streamlit reruns, not continuously in the background. A scheduler could run `python pipeline.py` periodically on a deployed system.
- CDC PLACES is a **structured** data source; documentation metadata is described as a future extension, not claimed to be mined.
- Only public aggregate information is included. Do not use for individual insurance eligibility or pricing.

## Run evidence captured on December 15, 2026

Screenshots in `../evidence/` record a working local implementation with 2,956 stored predictions, initial model run 1 (MAE 1.047583844, R² 0.769413292), and controlled changed-source run 2 (MAE 1.048259571, R² 0.768986053). A trial CSV value was changed from 15.4 to 15.2 to demonstrate change detection. The repository includes the original starter CSV, not the intentionally altered test file.

**Automation scope:** detection is triggered on application reruns or CLI execution; no continuously running scheduler is shipped. The application does not automate quote issuance or use county metrics for individual underwriting. The submitted dataset is structured county-level CSV, rather than unstructured documents.
