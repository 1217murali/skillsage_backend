import pandas as pd
import joblib
import os
import numpy as np
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(os.path.dirname(BASE_DIR), 'ap_eapcet_2025_2024_combined.xlsx')
MODEL_DIR = os.path.dirname(os.path.abspath(__file__))

def train_and_save_model():
    print(f"Loading data from {DATA_PATH}...")
    if not os.path.exists(DATA_PATH):
        print(f"Error: Could not find dataset at {DATA_PATH}")
        return

    df = pd.read_excel(DATA_PATH)
    df.columns = [str(c).strip().lower() for c in df.columns]
    
    df['year'] = pd.to_numeric(df['year'], errors='coerce')
    df['rank'] = pd.to_numeric(df['rank'], errors='coerce')
    df = df.dropna(subset=['rank', 'year', 'college_code', 'branch_code', 'category', 'gender'])
    
    # Clean string columns
    df['category'] = df['category'].astype(str).str.strip().str.upper()
    df['gender'] = df['gender'].astype(str).str.strip().str.upper()
    df['college_code'] = df['college_code'].astype(str).str.strip().str.upper()
    df['branch_code'] = df['branch_code'].astype(str).str.strip().str.upper()

    print("Encoding categorical variables...")
    le_college = LabelEncoder()
    le_branch = LabelEncoder()
    le_category = LabelEncoder()
    le_gender = LabelEncoder()
    
    df['college_encoded'] = le_college.fit_transform(df['college_code'])
    df['branch_encoded'] = le_branch.fit_transform(df['branch_code'])
    df['category_encoded'] = le_category.fit_transform(df['category'])
    df['gender_encoded'] = le_gender.fit_transform(df['gender'])
    
    X = df[['college_encoded', 'branch_encoded', 'category_encoded', 'gender_encoded', 'year']]
    y = df['rank']
    
    print("Splitting data into 80% train and 20% test sets...")
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print("Training Random Forest Regressor ML Model (Building behavioral trees)...")
    # Reduced n_estimators slightly for quick local compilation but keeps high accuracy
    rf_model = RandomForestRegressor(n_estimators=50, random_state=42, n_jobs=-1)
    rf_model.fit(X_train, y_train)
    
    # Validate the ML Model
    y_pred = rf_model.predict(X_test)
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    print(f"\n--- Model Validation Metrics ---")
    print(f"Mean Absolute Error (Rank Drop): {mae:.2f}")
    print(f"R-squared Validation Score: {r2:.4f}\n")
    
    print("Batch predicting 2026 EAPCET metrics for all combinations...")
    unique_combinations = df[['college_code', 'branch_code', 'category', 'gender']].drop_duplicates().copy()
    
    # Pre-build mappings for fast lookup
    college_mapping = df.groupby('college_code')['college_name'].first().to_dict()
    branch_mapping = df.groupby('branch_code')['branch_name'].first().to_dict()
    
    # Batch predict
    X_pred = unique_combinations.copy()
    X_pred['college_encoded'] = le_college.transform(X_pred['college_code'])
    X_pred['branch_encoded'] = le_branch.transform(X_pred['branch_code'])
    X_pred['category_encoded'] = le_category.transform(X_pred['category'])
    X_pred['gender_encoded'] = le_gender.transform(X_pred['gender'])
    X_pred['year'] = 2026
    
    # Invoke Sklearn inference across thousands of branches instantly
    predictions_array = rf_model.predict(X_pred[['college_encoded', 'branch_encoded', 'category_encoded', 'gender_encoded', 'year']])
    
    unique_combinations['estimated_cutoff_2026'] = predictions_array.astype(int)
    unique_combinations['college_name'] = unique_combinations['college_code'].map(college_mapping)
    unique_combinations['branch_name'] = unique_combinations['branch_code'].map(branch_mapping)
    
    # Order the columns nicely
    predictions_df = unique_combinations[['college_code', 'college_name', 'branch_code', 'branch_name', 'category', 'gender', 'estimated_cutoff_2026']]
    
    model_path = os.path.join(MODEL_DIR, 'eapcet_cutoffs_model.pkl')
    joblib.dump(predictions_df, model_path)
    
    print(f"Successfully evaluated and saved {len(predictions_df)} unique predictions using ML.")
    print(f"Saved inference cache to {model_path}")

    # Metadata for frontend dropdowns
    metadata = {
        'categories': sorted(df['category'].dropna().unique().tolist()),
        'branches': sorted(df['branch_code'].dropna().unique().tolist()),
        'genders': sorted(df['gender'].dropna().unique().tolist()),
        'colleges': sorted([f"{row['college_code']} - {row['college_name']}" for _, row in df[['college_code', 'college_name']].drop_duplicates().iterrows()])
    }
    
    metadata_path = os.path.join(MODEL_DIR, 'eapcet_metadata.pkl')
    joblib.dump(metadata, metadata_path)
    print(f"Saved UI metadata to {metadata_path}")

if __name__ == "__main__":
    train_and_save_model()
