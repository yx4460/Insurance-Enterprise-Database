"""Part IV: CDC PLACES -> model training -> PostgreSQL regional predictions.

Use only public, county-aggregated CDC PLACES measures. Never use these results for
individual insurance eligibility, pricing, diagnosis, or claims decisions.
"""
from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parent
DEFAULT_CSV = ROOT / 'data' / 'cdc_places_2025.csv'
MODEL_FILE = ROOT / 'models' / 'random_forest_current.joblib'
FEATURES = ['OBESITY_CrudePrev', 'LPA_CrudePrev', 'CSMOKING_CrudePrev', 'SLEEP_CrudePrev']
TARGET = 'DIABETES_CrudePrev'

DDL = '''
CREATE TABLE IF NOT EXISTS regional_ml_run (
  run_id BIGSERIAL PRIMARY KEY,
  source_sha256 CHAR(64) NOT NULL UNIQUE,
  source_filename TEXT NOT NULL,
  trained_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  record_count INTEGER NOT NULL,
  training_count INTEGER NOT NULL,
  test_count INTEGER NOT NULL,
  mae_percentage_points DOUBLE PRECISION NOT NULL,
  r2 DOUBLE PRECISION NOT NULL,
  model_name TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS regional_ml_prediction (
  run_id BIGINT NOT NULL REFERENCES regional_ml_run(run_id) ON DELETE CASCADE,
  county_fips VARCHAR(5) NOT NULL,
  state_abbr VARCHAR(2) NOT NULL,
  county_name TEXT NOT NULL,
  observed_diabetes_pct DOUBLE PRECISION,
  predicted_diabetes_pct DOUBLE PRECISION NOT NULL,
  PRIMARY KEY (run_id, county_fips)
);
CREATE INDEX IF NOT EXISTS idx_regional_ml_state ON regional_ml_prediction (state_abbr, run_id);
CREATE TABLE IF NOT EXISTS regional_county_review (
  county_fips VARCHAR(5) PRIMARY KEY,
  review_note TEXT NOT NULL DEFAULT '',
  review_status VARCHAR(20) NOT NULL DEFAULT 'Pending',
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT ck_regional_review_status CHECK (review_status IN ('Pending','Reviewed','Follow-up')),
  CONSTRAINT ck_regional_review_note_length CHECK (char_length(review_note) <= 2000)
);
'''


def read_source(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path, dtype={'CountyFIPS': 'string'}, low_memory=False)
    needed = ['CountyFIPS', 'CountyName', 'StateAbbr', TARGET] + FEATURES
    missing = sorted(set(needed) - set(frame.columns))
    if missing:
        raise ValueError(f'CSV missing required columns: {missing}')
    frame = frame[needed].copy()
    frame['CountyFIPS'] = frame['CountyFIPS'].astype('string').str.zfill(5)
    for column in FEATURES + [TARGET]:
        frame[column] = pd.to_numeric(frame[column], errors='coerce')
    frame = frame.dropna(subset=['CountyFIPS', 'StateAbbr', TARGET])
    frame = frame.drop_duplicates(subset=['CountyFIPS'], keep='first').reset_index(drop=True)
    if len(frame) < 30:
        raise ValueError('Not enough valid county records to train a model.')
    return frame


def train_and_predict(frame: pd.DataFrame):
    X = frame[FEATURES]
    y = frame[TARGET]
    ix_train, ix_test = train_test_split(np.arange(len(frame)), test_size=.20, random_state=42)

    def build_model():
        return Pipeline([
            ('imputer', SimpleImputer(strategy='median')),
            ('model', RandomForestRegressor(n_estimators=120, min_samples_leaf=4,
                                             max_features=.8, random_state=42, n_jobs=-1)),
        ])

    eval_model = build_model()
    eval_model.fit(X.iloc[ix_train], y.iloc[ix_train])
    test_prediction = eval_model.predict(X.iloc[ix_test])
    metrics = {
        'train_count': int(len(ix_train)),
        'test_count': int(len(ix_test)),
        'mae': float(mean_absolute_error(y.iloc[ix_test], test_prediction)),
        'r2': float(r2_score(y.iloc[ix_test], test_prediction)),
    }
    # Refit on all observations for the operational county-level display.
    full_model = build_model()
    full_model.fit(X, y)
    predictions = full_model.predict(X)
    return full_model, predictions, metrics


def get_engine():
    url = os.environ.get('DATABASE_URL', '').strip()
    if not url:
        raise RuntimeError('DATABASE_URL is missing. Set it to your local PostgreSQL URL.')
    return create_engine(url, pool_pre_ping=True)


def sync_if_changed(csv_path: Path = DEFAULT_CSV, *, engine=None):
    csv_path = Path(csv_path)
    if not csv_path.is_file():
        raise FileNotFoundError(f'No data file at {csv_path}')
    file_hash = hashlib.sha256(csv_path.read_bytes()).hexdigest()
    engine = engine or get_engine()
    with engine.begin() as connection:
        for statement in DDL.strip().split(';'):
            if statement.strip():
                connection.execute(text(statement))
        existing = connection.execute(
            text('SELECT run_id FROM regional_ml_run WHERE source_sha256 = :hash'),
            {'hash': file_hash},
        ).scalar()
        if existing is not None:
            return {'changed': False, 'run_id': int(existing), 'source_hash': file_hash}

    frame = read_source(csv_path)
    model, predictions, metrics = train_and_predict(frame)
    records = []
    for fips, state, county, observed, predicted in zip(
        frame['CountyFIPS'], frame['StateAbbr'], frame['CountyName'],
        frame[TARGET], predictions
    ):
        records.append({
            'county_fips': str(fips), 'state_abbr': str(state),
            'county_name': str(county), 'observed': float(observed),
            'predicted': float(predicted),
        })
    with engine.begin() as connection:
        run_id = connection.execute(text('''
            INSERT INTO regional_ml_run
              (source_sha256, source_filename, record_count, training_count,
               test_count, mae_percentage_points, r2, model_name)
            VALUES (:h, :file, :count, :train, :test, :mae, :r2, 'Random Forest')
            RETURNING run_id
        '''), {'h': file_hash, 'file': csv_path.name, 'count': len(frame),
               'train': metrics['train_count'], 'test': metrics['test_count'],
               'mae': metrics['mae'], 'r2': metrics['r2']}).scalar_one()
        for start in range(0, len(records), 400):
            batch = [{**r, 'run': int(run_id)} for r in records[start:start + 400]]
            connection.execute(text('''
                INSERT INTO regional_ml_prediction
                  (run_id, county_fips, state_abbr, county_name,
                   observed_diabetes_pct, predicted_diabetes_pct)
                VALUES (:run, :county_fips, :state_abbr, :county_name,
                        :observed, :predicted)
            '''), batch)
    MODEL_FILE.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({'pipeline': model, 'features': FEATURES, 'sha256': file_hash,
                 'metrics': metrics, 'run_id': run_id}, MODEL_FILE)
    return {'changed': True, 'run_id': int(run_id), 'source_hash': file_hash,
            'record_count': len(records), **metrics}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Synchronize CDC PLACES and retrain only if CSV changes')
    parser.add_argument('--csv', type=Path, default=DEFAULT_CSV)
    args = parser.parse_args()
    print(sync_if_changed(args.csv))
