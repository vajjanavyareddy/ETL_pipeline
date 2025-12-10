import os
import pandas as pd

def extract_data():
    """
    Download the Telco Customer Churn dataset and save it to /data/raw
    """
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # go up one level
    data_dir = os.path.join(base_dir, "data", "raw")
    os.makedirs(data_dir, exist_ok=True)

   
    url = "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv"

    
    df = pd.read_csv(url)

    
    raw_path = os.path.join(data_dir, "telco_raw.csv")
    df.to_csv(raw_path, index=False)

    print(f"✅ Telco raw data extracted and saved at: {raw_path}")
    print(raw_path)
    return raw_path

if __name__ == "__main__":
    extract_data()
