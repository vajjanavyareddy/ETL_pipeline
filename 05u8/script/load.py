import os
import time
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
        raise ValueError("❌ SUPABASE_URL or SUPABASE_KEY missing in .env")

    return create_client(url, key)


def insert_with_retry(
    supabase,
    table_name,
    records,
    max_retries=3,
    wait_seconds=2
):
    for attempt in range(1, max_retries + 1):
        try:
            response = supabase.table(table_name).insert(records).execute()

            
            if hasattr(response, "error") and response.error:
                raise Exception(response.error)

            return True

        except Exception as e:
            log(f"⚠️ Insert failed (attempt {attempt}/{max_retries}): {e}")

            if attempt < max_retries:
                log(f"⏳ Retrying in {wait_seconds} seconds...")
                time.sleep(wait_seconds)
            else:
                log("❌ Max retries reached. Skipping this batch.")
                return False



def load_to_supabase(
    staged_path: str,
    table_name: str = "telco_data",
    batch_size: int = 200
):
    if not os.path.exists(staged_path):
        log(f"❌ File not found: {staged_path}")
        return

    supabase = get_supabase_client()

 
    df = pd.read_csv(staged_path)

  
    df.columns = df.columns.str.strip().str.lower()

   
    allowed_columns = [
        "tenure",
        "monthlycharges",
        "totalcharges",
        "churn",
        "internetservice",
        "contract",
        "paymentmethod",
        "tenure_group",
        "monthly_charge_segment",
        "has_internet_service",
        "is_multi_line_user",
        "contract_type_code"
    ]

    
    df = df[allowed_columns]

    numeric_cols = [
        "tenure",
        "monthlycharges",
        "totalcharges",
        "has_internet_service",
        "is_multi_line_user",
        "contract_type_code"
    ]

    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")


    df = df.dropna(how="all")

    total_rows = len(df)
    log(f"📊 Loading {total_rows} rows into '{table_name}'")

    success_rows = 0
    failed_rows = 0

    for i in range(0, total_rows, batch_size):
        batch_df = df.iloc[i:i + batch_size]

      
        records = batch_df.where(pd.notnull(batch_df), None).to_dict("records")

        success = insert_with_retry(
            supabase=supabase,
            table_name=table_name,
            records=records,
            max_retries=3,
            wait_seconds=2
        )

        if success:
            end = min(i + batch_size, total_rows)
            log(f"✅ Inserted rows {i + 1}–{end}")
            success_rows += len(records)
        else:
            log(f"🚫 Skipped rows {i + 1}–{min(i + batch_size, total_rows)}")
            failed_rows += len(records)

    log(f"🎯 Load complete | Success: {success_rows} | Failed: {failed_rows}")



if __name__ == "__main__":
    staged_csv_path = os.path.join("..", "data", "staged", "telco_transformed.csv")
    load_to_supabase(staged_csv_path)
