import joblib
df = joblib.load('core/ml_models/eapcet_cutoffs_model.pkl')
print(df.columns)
print(df.head(2).to_dict('records'))
