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

# Team-contributed features: all searches use the current model run rather than hard-coded run 1.
st.divider()
st.header('Research and review tools')
st.caption('These database views support county-level research, not individual underwriting decisions.')
priority_tab, context_tab, compare_tab, history_tab = st.tabs([
    'Review queue', 'County context', 'State comparisons', 'Notes and run history'
])

with priority_tab:
    st.subheader('Review progress')
    with engine.connect() as conn:
        progress = pd.read_sql(text('''
            SELECT COUNT(*)::integer AS total,
              COUNT(*) FILTER (WHERE r.review_status IS NULL OR r.review_status = 'Pending')::integer AS pending,
              COUNT(*) FILTER (WHERE r.review_status = 'Follow-up')::integer AS follow_up,
              COUNT(*) FILTER (WHERE r.review_status = 'Reviewed')::integer AS reviewed
            FROM regional_ml_prediction p
            LEFT JOIN regional_county_review r ON r.county_fips = p.county_fips
            WHERE p.run_id = :run AND p.state_abbr = :state
        '''), conn, params={'run': outcome['run_id'], 'state': selected_state})
        queue = pd.read_sql(text('''
            SELECT p.county_fips AS "County FIPS", p.county_name AS "County",
              ROUND(p.observed_diabetes_pct::numeric, 2) AS "Observed (%)",
              ROUND(p.predicted_diabetes_pct::numeric, 2) AS "Fitted (%)",
              ROUND(ABS(p.observed_diabetes_pct - p.predicted_diabetes_pct)::numeric, 2)
                AS "Absolute gap (pp)",
              COALESCE(r.review_status, 'Pending') AS "Review status"
            FROM regional_ml_prediction p
            LEFT JOIN regional_county_review r ON r.county_fips = p.county_fips
            WHERE p.run_id = :run AND p.state_abbr = :state
              AND p.observed_diabetes_pct IS NOT NULL
              AND COALESCE(r.review_status, 'Pending') <> 'Reviewed'
            ORDER BY ABS(p.observed_diabetes_pct - p.predicted_diabetes_pct) DESC,
              p.county_fips
            LIMIT 5
        '''), conn, params={'run': outcome['run_id'], 'state': selected_state})
    p0 = progress.iloc[0]
    cols = st.columns(4)
    for col, title_, key_ in zip(cols,
        ['Counties', 'Pending', 'Follow-up', 'Reviewed'],
        ['total', 'pending', 'follow_up', 'reviewed']):
        col.metric(title_, int(p0[key_]))
    st.subheader('Five unreviewed counties with largest estimate gaps')
    st.dataframe(queue, use_container_width=True, hide_index=True)
    st.caption('Prioritization uses the absolute difference between observed and model-fitted county estimates; it does not rank individual risk.')

with context_tab:
    st.subheader(f'{selected_county}: context within {selected_state}')
    with engine.connect() as conn:
        context = pd.read_sql(text('''
            WITH ranked AS (
              SELECT county_fips, state_abbr, observed_diabetes_pct,
                CUME_DIST() OVER (PARTITION BY state_abbr ORDER BY observed_diabetes_pct) AS percentile
              FROM regional_ml_prediction
              WHERE run_id = :run AND state_abbr = :state
                AND observed_diabetes_pct IS NOT NULL
            ), state_avg AS (
              SELECT AVG(observed_diabetes_pct) AS avg_pct
              FROM regional_ml_prediction
              WHERE run_id = :run AND state_abbr = :state
                AND observed_diabetes_pct IS NOT NULL
            )
            SELECT ROUND(r.observed_diabetes_pct::numeric, 2) AS county_pct,
              ROUND(a.avg_pct::numeric, 2) AS state_mean_pct,
              ROUND((r.observed_diabetes_pct - a.avg_pct)::numeric, 2) AS difference_pp,
              ROUND((100 * r.percentile)::numeric, 2) AS percentile
            FROM ranked r CROSS JOIN state_avg a
            WHERE r.county_fips = :fips
        '''), conn, params={'run': outcome['run_id'], 'state': selected_state, 'fips': review_fips})
    if context.empty:
        st.info('No observed diabetes estimate available for this county.')
    else:
        r = context.iloc[0]
        cols = st.columns(4)
        for col, title_, key_, suffix in zip(cols,
            ['County estimate', 'Equal-county state mean', 'Difference', 'State percentile'],
            ['county_pct', 'state_mean_pct', 'difference_pp', 'percentile'],
            ['%', '%', ' pp', '%']):
            col.metric(title_, f'{float(r[key_]):+.2f}{suffix}' if key_ == 'difference_pp' else f'{float(r[key_]):.2f}{suffix}')
    st.caption('Percentile is CUME_DIST among counties in the same state, ordered by observed estimates. Every county has equal weight.')

with compare_tab:
    st.subheader('Counties meeting a research cutoff')
    default_states = [v for v in ['MS', 'AL', 'LA'] if v in states]
    chosen_states = st.multiselect('States to compare', states, default=default_states or states[:1])
    threshold = st.slider('Observed diabetes prevalence research cutoff (%)',
                          min_value=0.0, max_value=40.0, value=20.0, step=0.5)
    if chosen_states:
        with engine.connect() as conn:
            comparisons = pd.read_sql(text('''
                SELECT state_abbr AS "State", COUNT(*)::integer AS "Counties",
                  COUNT(*) FILTER (WHERE observed_diabetes_pct >= :cutoff)::integer
                    AS "Meeting cutoff",
                  ROUND((100.0 * COUNT(*) FILTER (WHERE observed_diabetes_pct >= :cutoff)
                    / NULLIF(COUNT(*), 0))::numeric, 2) AS "Share (%)"
                FROM regional_ml_prediction
                WHERE run_id = :run AND state_abbr = ANY(:states)
                  AND observed_diabetes_pct IS NOT NULL
                GROUP BY state_abbr ORDER BY "Share (%)" DESC, state_abbr
            '''), conn, params={'run': outcome['run_id'], 'states': chosen_states, 'cutoff': threshold})
        st.dataframe(comparisons, use_container_width=True, hide_index=True)
        st.caption('This user-selected cutoff is exploratory, not a medical, eligibility, or underwriting threshold.')
    else:
        st.info('Select one or more states.')

with history_tab:
    st.subheader('Search saved review notes')
    keyword = st.text_input('Keyword (case-insensitive)', value='research')
    if keyword.strip():
        with engine.connect() as conn:
            matching = pd.read_sql(text('''
                SELECT p.county_fips AS "County FIPS", p.county_name AS "County",
                  r.review_status AS "Status", r.review_note AS "Saved note"
                FROM regional_county_review r
                JOIN regional_ml_prediction p ON p.county_fips = r.county_fips
                WHERE p.run_id = :run AND p.state_abbr = :state
                  AND r.review_note ILIKE :pattern
                ORDER BY p.county_name, p.county_fips
            '''), conn, params={'run': outcome['run_id'], 'state': selected_state,
                                'pattern': '%' + keyword.strip() + '%'})
        st.dataframe(matching, use_container_width=True, hide_index=True)
    st.subheader('Model evaluation changes between runs')
    with engine.connect() as conn:
        changes = pd.read_sql(text('''
            WITH h AS (
              SELECT run_id, record_count, mae_percentage_points, r2,
                LAG(mae_percentage_points) OVER (ORDER BY run_id) AS previous_mae,
                LAG(r2) OVER (ORDER BY run_id) AS previous_r2
              FROM regional_ml_run
            )
            SELECT run_id AS "Run", record_count AS "Counties",
              ROUND(mae_percentage_points::numeric, 4) AS "MAE (pp)",
              ROUND(r2::numeric, 4) AS "R²",
              ROUND((mae_percentage_points - previous_mae)::numeric, 4) AS "Δ MAE (pp)",
              ROUND((r2 - previous_r2)::numeric, 4) AS "Δ R²"
            FROM h ORDER BY run_id DESC
        '''), conn)
    st.dataframe(changes, use_container_width=True, hide_index=True)
    st.caption('A change in metrics is descriptive and is not, by itself, proof of model improvement.')
    if len(runs) > 1:
        st.subheader('Observed county value changes between two data runs')
        run_ids = runs['run_id'].astype(int).tolist()
        old_run = st.selectbox('Earlier run', sorted(run_ids)[:-1],
                               index=0)
        newer_options = [r for r in sorted(run_ids) if r > old_run]
        new_run = st.selectbox('Later run', newer_options)
        with engine.connect() as conn:
            changed_counties = pd.read_sql(text('''
                SELECT a.state_abbr AS "State", a.county_name AS "County",
                  a.county_fips AS "County FIPS",
                  ROUND(a.observed_diabetes_pct::numeric, 2) AS "Old observed (%)",
                  ROUND(b.observed_diabetes_pct::numeric, 2) AS "New observed (%)",
                  ROUND((b.observed_diabetes_pct - a.observed_diabetes_pct)::numeric, 2)
                    AS "Change (pp)"
                FROM regional_ml_prediction a
                JOIN regional_ml_prediction b ON b.county_fips = a.county_fips
                WHERE a.run_id = :old AND b.run_id = :new
                  AND a.observed_diabetes_pct IS DISTINCT FROM b.observed_diabetes_pct
                ORDER BY a.state_abbr, a.county_fips
            '''), conn, params={'old': old_run, 'new': new_run})
        st.dataframe(changed_counties, use_container_width=True, hide_index=True)
        st.caption('These differences may come from a controlled CSV edit, not a real longitudinal change in county health.')

st.subheader('Training history and source version')
st.dataframe(runs, use_container_width=True, hide_index=True)
st.caption('Random Forest was evaluated on a fixed 80/20 holdout. The operational fitted estimates are refit on the available data; they are not forecasts for future years.')
st.warning('Population-level research context only. Do not use to determine individual insurance rates, eligibility, or medical diagnosis.')
st.markdown('**Update demo:** Replace `data/cdc_places_2025.csv` with a revised compatible CSV and click Rerun in Streamlit. A changed SHA-256 triggers retraining and a new database run.')
