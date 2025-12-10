import os
import pandas as pd
from supabase import create_client
from dotenv import load_dotenv
import matplotlib.pyplot as plt
import seaborn as sns

# --------------------------------------------------
# Logger
# --------------------------------------------------
def log(message: str):
    print(f"[{pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}")

# --------------------------------------------------
# Supabase Client
# --------------------------------------------------
def get_supabase_client():
    load_dotenv()
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")
    if not url or not key:
        raise ValueError("❌ SUPABASE_URL or SUPABASE_KEY missing in .env")
    return create_client(url, key)

# --------------------------------------------------
# Fetch data
# --------------------------------------------------
def fetch_telco_data(table_name="telco_data"):
    supabase = get_supabase_client()
    result = supabase.table(table_name).select("*").execute()
    if not result.data:
        raise ValueError(f"No data found in Supabase table '{table_name}'")
    df = pd.DataFrame(result.data)
    df.columns = df.columns.str.strip().str.lower()
    return df

# --------------------------------------------------
# Generate metrics
# --------------------------------------------------
def generate_metrics(df: pd.DataFrame):
    metrics = {}
    metrics['total_customers'] = len(df)
    metrics['churn_percentage'] = round(df['churn'].map({'Yes':1,'No':0}).mean() * 100, 2)
    metrics['avg_monthly_charges_per_contract'] = df.groupby('contract')['monthlycharges'].mean().to_dict()
    metrics['tenure_group_counts'] = df['tenure_group'].value_counts().to_dict() if 'tenure_group' in df.columns else {}
    metrics['internet_service_distribution'] = df['internetservice'].value_counts().to_dict() if 'internetservice' in df.columns else {}
    metrics['churn_vs_tenure_pivot'] = pd.pivot_table(
        df,
        index='tenure_group',
        columns='churn',
        values='id',
        aggfunc='count',
        fill_value=0
    )
    return metrics

# --------------------------------------------------
# Generate visualizations
# --------------------------------------------------
def generate_visualizations(df: pd.DataFrame, root_dir=None):
    if root_dir is None:
        root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    output_dir = os.path.join(root_dir, "data", "processed", "figures")
    os.makedirs(output_dir, exist_ok=True)

    # Churn rate by Monthly Charge Segment
    if 'monthly_charge_segment' in df.columns:
        plt.figure(figsize=(6,4))
        sns.barplot(
            x='monthly_charge_segment',
            y=df['churn'].map({'Yes':1,'No':0}),
            data=df
        )
        plt.ylabel("Churn Rate")
        plt.title("Churn Rate by Monthly Charge Segment")
        plt.savefig(os.path.join(output_dir, "churn_by_monthly_segment.png"))
        plt.close()

    # Histogram of TotalCharges
    if 'totalcharges' in df.columns:
        plt.figure(figsize=(6,4))
        sns.histplot(df['totalcharges'].dropna(), bins=30, kde=True)
        plt.title("Histogram of TotalCharges")
        plt.xlabel("TotalCharges")
        plt.ylabel("Count")
        plt.savefig(os.path.join(output_dir, "totalcharges_histogram.png"))
        plt.close()

    # Bar plot of Contract types
    if 'contract' in df.columns:
        plt.figure(figsize=(6,4))
        sns.countplot(x='contract', data=df)
        plt.title("Count of Contract Types")
        plt.xlabel("Contract")
        plt.ylabel("Count")
        plt.savefig(os.path.join(output_dir, "contract_type_counts.png"))
        plt.close()

    log(f"✅ Visualizations saved to: {output_dir}")

# --------------------------------------------------
# Save CSV summary
# --------------------------------------------------
def save_summary_csv(df: pd.DataFrame, root_dir=None):
    if root_dir is None:
        root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    output_dir = os.path.join(root_dir, "data", "processed")
    os.makedirs(output_dir, exist_ok=True)
    summary_path = os.path.join(output_dir, "analysis_summary.csv")

    summary_cols = [
        'tenure', 'monthlycharges', 'totalcharges', 'churn',
        'tenure_group', 'monthly_charge_segment', 'contract', 'internetservice'
    ]
    df[summary_cols].to_csv(summary_path, index=False)
    log(f"✅ Analysis summary CSV saved at: {summary_path}")

# --------------------------------------------------
# Main ETL Analysis
# --------------------------------------------------
if __name__ == "__main__":
    log("📌 Fetching telco_data from Supabase...")
    df = fetch_telco_data()
    log(f"📊 Fetched {len(df)} rows.")

    log("🔍 Generating metrics...")
    metrics = generate_metrics(df)
    log(f" Metrics summary:\n{metrics}")

    log("📈 Generating visualizations...")
    generate_visualizations(df)

    log("💾 Saving analysis summary CSV...")
    save_summary_csv(df)

    log("🎯 ETL analysis completed successfully!")
