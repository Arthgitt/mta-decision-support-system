import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()
SUPABASE_DB_URL = os.getenv("SUPABASE_DB_URL")

def run_sql_schema():
    print(f"Connecting to database...")
    try:
        conn = psycopg2.connect(SUPABASE_DB_URL)
        conn.autocommit = True
        cursor = conn.cursor()
        
        with open("sql/schema.sql", "r") as f:
            sql = f.read()
            
        print("Executing schema.sql on Supabase...")
        cursor.execute(sql)
        print("Schema successfully executed! PostGIS and Tables are created.")
        
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Error executing schema: {e}")

if __name__ == "__main__":
    run_sql_schema()
