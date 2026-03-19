import pandas as pd
df = pd.read_excel('ap_eapcet_2025_2024_combined.xlsx')
df.columns = [str(c).strip().lower() for c in df.columns]
df['year'] = pd.to_numeric(df['year'], errors='coerce')
df['rank'] = pd.to_numeric(df['rank'], errors='coerce')
df = df.dropna(subset=['rank'])
groups = df.groupby(['college_code', 'branch_code', 'category', 'gender'])
both_count = 0
for name, group in groups:
    if 2025 in group['year'].values and 2024 in group['year'].values:
        both_count += 1
print('Total unique groups by codes:', len(groups))
print('Groups with BOTH 2024 and 2025 data:', both_count)
