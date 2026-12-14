# Part IV: Staff review and optional update checks

## Review evidence (new feature; run on your Mac before claiming verified)
1. Replace the existing `app.py` and `pipeline.py` with this version. Back up the originals first.
2. Stop Streamlit with Ctrl+C and restart with `python -m streamlit run app.py` using the same `DATABASE_URL`.
3. Select a state and a county (e.g., MS / Adams). Enter a sample research note (not personal data), set status **Reviewed**, and click **Save review to PostgreSQL**.
4. Select another county and return. Confirm the note and status reappear.
5. In pgAdmin run `review_verification_queries.sql`; save screenshots of the form and SELECT result.

The new `regional_county_review` table is created automatically on next startup. Notes are keyed by county FIPS, separate from model-version predictions so notes persist across retraining. It uses parameterized SQL with SQLAlchemy (SQLAlchemy Core, not ORM-mapped entities). This has not been executed against the user's live database by the assistant.

## Optional scheduled checks (not yet configured or tested)
The app already checks source SHA-256 on each app rerun. You can arrange periodic checks with a Mac `launchd` LaunchAgent or another scheduler to run `run_update_check.sh`. The scheduler must be configured with access to your local environment and `DATABASE_URL` without hardcoding credentials in the repository. Do not claim unattended monitoring until a real scheduler execution has been verified. Do not commit passwords, logs, `.env`, or trained models with sensitive information.

The CDC PLACES CSV is structured county data. Free-text staff reviews are unstructured *notes*, not a mined independent medical source. Notes never become input features of the model.
