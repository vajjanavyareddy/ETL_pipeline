import os
import pandas as pd
from supabase import create_client
from dotenv import load_dotenv
from datetime import datetime



def log(message: str):
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}")


def get_supabase_client():
    load_dotenv()
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")

    if not url or not key:
        raise ValueError(" SUPABASE_URL or SUPABASE_KEY missing")

    return create_client(url, key)



def validate_data(
    staged_csv_path: str,
    table_name: str = "telco_data"
):
    log("🔍 Starting validation...")

    
    if not os.path.exists(staged_csv_path):
        log(" CSV file not found")
        return

    df = pd.read_csv(staged_csv_path)
    df.columns = df.columns.str.strip().str.lower()

    original_row_count = len(df)

   
    mandatory_cols = ["tenure", "monthlycharges", "totalcharges"]
    missing_issues = {}

    for col in mandatory_cols:
        missing = df[col].isna().sum()
        missing_issues[col] = missing

   
    unique_rows = len(df.drop_duplicates())

    
    tenure_groups = df["tenure_group"].dropna().unique()
    charge_segments = df["monthly_charge_segment"].dropna().unique()

    valid_codes = {0, 1, 2}
    invalid_codes = set(df["contract_type_code"].dropna().unique()) - valid_codes

    supabase = get_supabase_client()
    response = supabase.table(table_name).select("*", count="exact").execute()
    supabase_row_count = response.count if response else 0

 
    print("\n" + "=" * 50)
    print(" VALIDATION SUMMARY") 
    print("=" * 50)

    print(f" CSV Row Count           : {original_row_count}")
    print(f" Supabase Row Count      : {supabase_row_count}")
    print(f" Unique Rows in CSV      : {unique_rows}")

    print("\n Missing Value Check:")
    for col, cnt in missing_issues.items():
        status = " OK" if cnt == 0 else f" {cnt} missing"
        print(f"   - {col:<15}: {status}")

    print("\n Segment Presence:")
    print(f"   - tenure_group segments           : {list(tenure_groups)}")
    print(f"   - monthly_charge_segment segments : {list(charge_segments)}")

    print("\n Contract Type Codes:")
    if invalid_codes:
        print(f"    Invalid codes found: {invalid_codes}")
    else:
        print("    Only valid codes {0,1,2}")

    print("\n Row Count Validation:")
    if original_row_count == supabase_row_count == unique_rows:
        print("    CSV, Unique, and Supabase counts MATCH")
    else:
        print("    Row count mismatch detected")

    print("=" * 50)
    log(" Validation completed")



if __name__ == "__main__":
    staged_csv_path = os.path.join("..", "data", "staged", "telco_transformed.csv")
    validate_data(staged_csv_path)
