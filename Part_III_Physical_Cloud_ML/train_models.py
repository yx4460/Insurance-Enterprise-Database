"""Train county-level prevalence models on the uploaded 2025 CDC PLACES GIS-friendly CSV.
Run: python train_models.py /path/to/PLACES_original.csv
Requires pandas numpy scikit-learn joblib matplotlib. No patient-level data is used.
"""
import sys, pathlib
import pandas as pd, numpy as np, joblib
from sklearn.model_selection import train_test_split, GroupShuffleSplit
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
if len(sys.argv)<2: raise SystemExit('Usage: python train_models.py /path/to/PLACES.csv')
df=pd.read_csv(sys.argv[1],dtype={'CountyFIPS':str})
features=['OBESITY_CrudePrev','LPA_CrudePrev','CSMOKING_CrudePrev','SLEEP_CrudePrev']; target='DIABETES_CrudePrev'
for c in features+[target]: df[c]=pd.to_numeric(df[c],errors='coerce')
df=df.loc[df[target].notna()].copy(); x=df[features];y=df[target]
tr,te=train_test_split(np.arange(len(df)),test_size=.20,random_state=42)
models={'Linear Regression':LinearRegression(),'Random Forest':RandomForestRegressor(n_estimators=120,min_samples_leaf=4,max_features=.8,random_state=42,n_jobs=-1)}
for name,est in models.items():
 pipe=Pipeline([('imputer',SimpleImputer(strategy='median')),('model',est)])
 pipe.fit(x.iloc[tr],y.iloc[tr]);p=pipe.predict(x.iloc[te]);print(name,'MAE',round(mean_absolute_error(y.iloc[te],p),4),'RMSE',round(float(np.sqrt(mean_squared_error(y.iloc[te],p))),4),'R2',round(r2_score(y.iloc[te],p),4))
 joblib.dump(pipe,pathlib.Path(__file__).parent/(name.lower().replace(' ','_')+'_retrained.joblib'))
# Optional geographically held-out evaluation groups entire states.
it,iv=next(GroupShuffleSplit(n_splits=1,test_size=.2,random_state=42).split(x,y,groups=df['StateAbbr']))
pipe=Pipeline([('imputer',SimpleImputer(strategy='median')),('model',RandomForestRegressor(n_estimators=120,min_samples_leaf=4,max_features=.8,random_state=42,n_jobs=-1))]);pipe.fit(x.iloc[it],y.iloc[it]);p=pipe.predict(x.iloc[iv]);print('State-holdout RF',len(iv),'counties, MAE',round(mean_absolute_error(y.iloc[iv],p),4),'R2',round(r2_score(y.iloc[iv],p),4))
