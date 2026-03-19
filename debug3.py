import joblib
df = joblib.load('core/ml_models/eapcet_cutoffs_model.pkl')
both_missing = df[(df['actual_cutoff_2024'] == 0) & (df['actual_cutoff_2025'] == 0)]
both_present = df[(df['actual_cutoff_2024'] > 0) & (df['actual_cutoff_2025'] > 0)]
print('Total groups:', len(df))
print('Groups with both missing:', len(both_missing))
print('Groups with both present:', len(both_present))
print('Total 2025 > 0:', len(df[df['actual_cutoff_2025'] > 0]))
print('Total 2024 > 0:', len(df[df['actual_cutoff_2024'] > 0]))
