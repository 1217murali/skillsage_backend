import pandas as pd
import joblib
import os
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(os.path.dirname(BASE_DIR), 'ap_eapcet_2025_2024_combined.xlsx')
MODEL_DIR = os.path.dirname(os.path.abspath(__file__))

def train_and_save_model():
    print(f"Loading data from {DATA_PATH}...")
    if not os.path.exists(DATA_PATH):
        print(f"Error: Could not find dataset at {DATA_PATH}")
        return

    # Load the excel file
    df = pd.read_excel(DATA_PATH)
    
    # Clean column names (strip whitespace, lowercase)
    df.columns = [str(c).strip().lower() for c in df.columns]
    
    # Required columns according to the screenshot
    # rank, gender, category, branch_code, branch_name, college_code, college_name, year
    
    # We will build a trend-based cutoff estimator
    # For each (college, branch, category, gender), calculate expected 2026 cutoff
    
    # Convert rank to numeric just in case there are strings
    df['year'] = pd.to_numeric(df['year'], errors='coerce')
    df['rank'] = pd.to_numeric(df['rank'], errors='coerce')
    df = df.dropna(subset=['rank'])
    
    print("Calculating expected 2026 cutoffs based on historical trends...")
    
    groups = df.groupby(['college_code', 'branch_code', 'category', 'gender'])
    
    processed_records = []
    
    for name, group in groups:
        # Expected rank for 2026
        # To be safe, we will take the average rank of the available years.
        # Alternatively, use the most recent year's rank if average is too skewed.
        avg_rank = group['rank'].mean()
        min_rank = group['rank'].min() # Toughest rank
        max_rank = group['rank'].max() # Easiest rank
        
        # We will use the average rank + a tiny relaxation margin (or just average) as the standard estimated cutoff
        estimated_cutoff_2026 = int((avg_rank + max_rank) / 2) # slightly optimistic but safe average
        
        # Get actual 2025 and 2024 cutoffs
        cutoff_2025_df = group[group['year'] == 2025]
        actual_cutoff_2025 = int(cutoff_2025_df['rank'].min()) if not cutoff_2025_df.empty else 0

        cutoff_2024_df = group[group['year'] == 2024]
        actual_cutoff_2024 = int(cutoff_2024_df['rank'].min()) if not cutoff_2024_df.empty else 0
        
        college_name_val = group['college_name'].dropna().iloc[0] if not group['college_name'].dropna().empty else name[0]
        branch_name_val = group['branch_name'].dropna().iloc[0] if not group['branch_name'].dropna().empty else name[1]
        
        processed_records.append({
            'college_code': name[0],
            'college_name': college_name_val,
            'branch_code': name[1],
            'branch_name': branch_name_val,
            'category': name[2].strip().upper() if isinstance(name[2], str) else name[2],
            'gender': name[3].strip().upper() if isinstance(name[3], str) else name[3],
            'estimated_cutoff_2026': estimated_cutoff_2026,
            'historical_min': int(min_rank),
            'historical_max': int(max_rank),
            'actual_cutoff_2025': actual_cutoff_2025,
            'actual_cutoff_2024': actual_cutoff_2024
        })
        
    cutoff_df = pd.DataFrame(processed_records)
    
    # Save the processed dataset as our "model"
    model_path = os.path.join(MODEL_DIR, 'eapcet_cutoffs_model.pkl')
    joblib.dump(cutoff_df, model_path)
    print(f"Successfully processed {len(cutoff_df)} unique college-branch-category combinations.")
    print(f"Saved cutoff model to {model_path}")
    
    # Also Extract all unique categories and branches for frontend dropdowns
    categories = sorted(cutoff_df['category'].dropna().unique().tolist())
    branches = sorted(cutoff_df['branch_code'].dropna().unique().tolist())
    genders = sorted(cutoff_df['gender'].dropna().unique().tolist())
    
    # Extract unique colleges as well. A tuple of (college_code, college_name) or just formatted strings.
    # Let's save a combined list like [ "SRIT - SRINIVASA RAMANUJAN INST OF TECHNOLOGY", ... ]
    unique_colleges_df = cutoff_df[['college_code', 'college_name']].drop_duplicates().sort_values('college_code')
    colleges = [f"{row['college_code']} - {row['college_name']}" for _, row in unique_colleges_df.iterrows()]
    
    metadata = {
        'categories': categories,
        'branches': branches,
        'genders': genders,
        'colleges': colleges
    }
    
    metadata_path = os.path.join(MODEL_DIR, 'eapcet_metadata.pkl')
    joblib.dump(metadata, metadata_path)
    print(f"Saved metadata to {metadata_path}")

if __name__ == "__main__":
    train_and_save_model()
