import joblib
df = joblib.load('core/ml_models/eapcet_cutoffs_model.pkl')
print(df.head(5).to_dict('records'))
