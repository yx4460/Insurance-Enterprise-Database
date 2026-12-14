"""Streamlit application: Insurance Regional Health Analytics (Part IV)."""
import pandas as pd
import streamlit as st
from sqlalchemy import text
from pipeline import get_engine, sync_if_changed, DEFAULT_CSV

st.set_page_config(page_title='Regional Health Analytics', layout='wide')
st.title('Insurance Regional Health Analytics')
st.caption('CSCI-GA.2433 Part IV | CDC PLACES 2025 | county-level estimates, not individual diagnoses')

try:
    engine = get_engine()
    # On each app rerun, SHA-256 detection prevents unnecessary retraining.
    outcome = sync_if_changed(DEFAULT_CSV, engine=engine)
except Exception as exc:
    st.error(f'Database or source error: {exc}')
    st.info('Check DATABASE_URL, confirm PostgreSQL is running, and verify data/cdc_places_2025.csv exists.')
    st.stop()

if outcome['changed']:
    st.success(f'New data detected. Model retrained and {outcome["record_count"]:,} county records saved (run {outcome["run_id"]}).')
else:
    st.info(f'No change to source data. Reusing saved model run {outcome["run_id"]}.')

with engine.connect() as conn:
    runs = pd.read_sql(text('''SELECT run_id, trained_at, record_count,
        mae_percentage_points, r2, left(source_sha256,12) AS source_hash
        FROM regional_ml_run ORDER BY run_id DESC LIMIT 10'''), conn)
    states = pd.read_sql(text('''SELECT DISTINCT state_abbr FROM regional_ml_prediction
       WHERE run_id = :run ORDER BY state_abbr'''), conn, params={'run': outcome['run_id']})['state_abbr'].tolist()

selected_state = st.selectbox('Choose a U.S. state', states, index=states.index('MS') if 'MS' in states else 0)
with engine.connect() as conn:
    county = pd.read_sql(text('''SELECT county_fips AS "County FIPS", county_name AS "County",
       observed_diabetes_pct AS "Observed crude diabetes (%)",
       predicted_diabetes_pct AS "Model fitted estimate (%)"
       FROM regional_ml_prediction
       WHERE run_id = :run AND state_abbr = :state ORDER BY county_name'''),
       conn, params={'run': outcome['run_id'], 'state': selected_state})

st.subheader(f'County results: {selected_state}')
st.metric('Counties', len(county))
left, right = st.columns(2)
with left:
    st.metric('Average observed county estimate', f'{county["Observed crude diabetes (%)"].mean():.2f}%')
with right:
    st.metric('Average model fitted estimate', f'{county["Model fitted estimate (%)"].mean():.2f}%')
st.dataframe(county, use_container_width=True, hide_index=True)
st.bar_chart(county.set_index('County')[['Observed crude diabetes (%)', 'Model fitted estimate (%)']].head(20))

# Human-in-the-loop review: notes are not part of the model input, and persist across runs.
st.subheader('County lookup and staff review')
county_options = county['County'].tolist()
selected_county = st.selectbox('Choose a county to review', county_options)
chosen = county[county['County'] == selected_county].iloc[0]
review_fips = str(chosen['County FIPS']).zfill(5)
st.write(f'**County FIPS:** {review_fips}  |  **Observed:** {chosen["Observed crude diabetes (%)"]:.2f}%  |  **Model fitted estimate:** {chosen["Model fitted estimate (%)"]:.2f}%')
with engine.connect() as conn:
    previous = conn.execute(text('''SELECT review_note, review_status, updated_at
        FROM regional_county_review WHERE county_fips = :fips'''), {'fips': review_fips}).mappings().first()
if previous:
    st.caption(f'Saved staff review: {previous["review_status"]} | last updated {previous["updated_at"]}')
else:
    st.caption('No staff review has been saved for this county.')
with st.form(key=f'review_{review_fips}'):
    note = st.text_area('Review note (county-level research only)', value=previous['review_note'] if previous else '', max_chars=2000)
    status_options = ['Pending', 'Reviewed', 'Follow-up']
    current_status = previous['review_status'] if previous else 'Pending'
    status = st.selectbox('Review status', status_options, index=status_options.index(current_status))
    save = st.form_submit_button('Save review to PostgreSQL')
if save:
    with engine.begin() as conn:
        conn.execute(text('''INSERT INTO regional_county_review
           (county_fips, review_note, review_status) VALUES (:fips,:note,:status)
           ON CONFLICT (county_fips) DO UPDATE SET
           review_note = EXCLUDED.review_note,
           review_status = EXCLUDED.review_status,
           updated_at = NOW()'''), {'fips': review_fips, 'note': note, 'status': status})
    st.success('County review saved to PostgreSQL. Select this county again to verify persistence.')

st.subheader('Training history and source version')
st.dataframe(runs, use_container_width=True, hide_index=True)
st.caption('Random Forest was evaluated on a fixed 80/20 holdout. The operational fitted estimates are refit on the available data; they are not forecasts for future years.')
st.warning('Population-level research context only. Do not use to determine individual insurance rates, eligibility, or medical diagnosis.')
st.markdown('**Update demo:** Replace `data/cdc_places_2025.csv` with a revised compatible CSV and click Rerun in Streamlit. A changed SHA-256 triggers retraining and a new database run.')
