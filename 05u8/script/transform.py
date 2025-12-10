import os
import pandas as pd
from extract import extract_data  

def clean_and_engineer_telco(df):
    """
    Clean and perform feature engineering on Telco dataset.
    """
    
    str_cols = df.select_dtypes(include=['object']).columns
    df[str_cols] = df[str_cols].apply(lambda col: col.str.strip())

    
    df['TotalCharges'] = pd.to_numeric(df['TotalCharges'], errors='coerce')

  
    for col in ['tenure', 'MonthlyCharges', 'TotalCharges']:
        df[col] = df[col].fillna(df[col].median())

    
    cat_cols = df.select_dtypes(include=['object']).columns
    df[cat_cols] = df[cat_cols].fillna('Unknown')

   
    df['tenure_group'] = pd.cut(
        df['tenure'],
        bins=[0, 12, 36, 60, float('inf')],
        labels=['New', 'Regular', 'Loyal', 'Champion'],
        right=True
    )

   
    df['monthly_charge_segment'] = pd.cut(
        df['MonthlyCharges'],
        bins=[-float('inf'), 30, 70, float('inf')],
        labels=['Low', 'Medium', 'High'],
        right=False
    )

    
    df['has_internet_service'] = df['InternetService'].replace({'DSL':1, 'Fiber optic':1, 'No':0})

    
    df['is_multi_line_user'] = df['MultipleLines'].apply(lambda x: 1 if x == 'Yes' else 0)

   
    df['contract_type_code'] = df['Contract'].replace({
        'Month-to-month': 0,
        'One year': 1,
        'Two year': 2
    })

    
    df = df.drop(columns=['customerID','gender'])

    return df


def transform_data(raw_path):
    """
    Transform the raw Telco CSV and save staged CSV.
    """
    df = pd.read_csv(raw_path)
    df_cleaned = clean_and_engineer_telco(df)

    
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    staged_dir = os.path.join(base_dir, "data", "staged")
    os.makedirs(staged_dir, exist_ok=True)

    staged_path = os.path.join(staged_dir, "telco_transformed.csv")
    df_cleaned.to_csv(staged_path, index=False)

    print(f"✅ Data transformed and saved to: {staged_path}")
    return staged_path


if __name__ == "__main__":
    
    raw_path = extract_data()

   
    transform_data(raw_path)
