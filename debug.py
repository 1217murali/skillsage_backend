import pandas as pd
df = pd.read_excel('ap_eapcet_2025_2024_combined.xlsx')
df.columns = [str(c).strip().lower() for c in df.columns]
df['year'] = pd.to_numeric(df['year'], errors='coerce')
df['rank'] = pd.to_numeric(df['rank'], errors='coerce')
df = df.dropna(subset=['rank'])
groups = df.groupby(['college_code', 'college_name', 'branch_code', 'branch_name', 'category', 'gender'])
for name, group in groups:
    cutoff_2025_df = group[group['year'] == 2025]
    print('Group:', name)
    print('All years in group:', group['year'].tolist())
    print('2025 count:', len(cutoff_2025_df))
    if not cutoff_2025_df.empty:
        print('Min:', cutoff_2025_df['rank'].min())
    break
