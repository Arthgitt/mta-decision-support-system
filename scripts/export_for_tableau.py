import os
import pandas as pd
import psycopg2
from dotenv import load_dotenv

load_dotenv()
SUPABASE_DB_URL = os.getenv("SUPABASE_DB_URL")

def export_for_tableau():
    print("Connecting to database to extract Tableau-ready dataset...")
    try:
        conn = psycopg2.connect(SUPABASE_DB_URL)
        
        # We need ALL the data from the view to build the dashboard
        query = "SELECT * FROM v_station_friction_daily;"
        df = pd.read_sql(query, conn)
        conn.close()
        
        # Save as CSV so Tableau Public can read it via "Text file"
        filename = "tableau_export_friction_data.csv"
        df.to_csv(filename, index=False)
        print(f"Success! Exported {len(df)} rows to {filename}")
        
    except Exception as e:
        print(f"Error executing export: {e}")

if __name__ == "__main__":
    export_for_tableau()
