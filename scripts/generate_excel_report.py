import os
import pandas as pd
import psycopg2
from datetime import datetime
from dotenv import load_dotenv

# Load env vars
load_dotenv()
SUPABASE_DB_URL = os.getenv("SUPABASE_DB_URL")

def get_friction_data():
    """Fetches the daily friction report from Supabase view."""
    if not SUPABASE_DB_URL:
        print("Warning: No database connection. Generating dummy data for demonstration.")
        return generate_dummy_data()

    try:
        conn = psycopg2.connect(SUPABASE_DB_URL)
        query = "SELECT * FROM v_station_friction_daily ORDER BY friction_score DESC LIMIT 50;"
        df = pd.read_sql(query, conn)
        conn.close()
        return df
    except Exception as e:
        print(f"Error fetching data from database: {e}")
        return generate_dummy_data()

def generate_dummy_data():
    """Generates fake data if DB is not connected yet."""
    data = [
        {"station_id": "1", "station_name": "Times Sq-42 St", "borough": "M", "lines": "1,2,3,7,N,Q,R,W,S", "total_outages": 3, "elevator_outages": 1, "escalator_outages": 2, "daily_ridership": 150000, "friction_score": 25.1},
        {"station_id": "2", "station_name": "Jackson Hts-Roosevelt Av", "borough": "Q", "lines": "7,E,F,M,R", "total_outages": 2, "elevator_outages": 0, "escalator_outages": 2, "daily_ridership": 80000, "friction_score": 18.5},
        {"station_id": "3", "station_name": "Atlantic Av-Barclays Ctr", "borough": "B", "lines": "2,3,4,5,B,D,N,Q,R", "total_outages": 1, "elevator_outages": 1, "escalator_outages": 0, "daily_ridership": 95000, "friction_score": 8.7},
        {"station_id": "4", "station_name": "Crown Hts-Utica Av", "borough": "B", "lines": "3,4", "total_outages": 0, "elevator_outages": 0, "escalator_outages": 0, "daily_ridership": 35000, "friction_score": 0.0},
    ]
    return pd.DataFrame(data)

def create_excel_report(df, filename="MTA_Station_Action_Report.xlsx"):
    """Generates a stylized Excel report answering the 'Develop Reporting Methods' JD requirement."""
    print(f"Generating Excel report: {filename}...")
    
    # Standardize missing/zero friction scores
    df['friction_score'] = df.get('friction_score', 0).fillna(0)
    
    # Sort by Friction Score descending
    df = df.sort_values(by="friction_score", ascending=False)
    
    # Drop lat/long for the action report if it exists
    cols_to_drop = ['latitude', 'longitude', 'ridership_date']
    df = df.drop(columns=[c for c in cols_to_drop if c in df.columns], errors='ignore')

    # Rename columns for presentation
    df = df.rename(columns={
        "station_id": "Station ID",
        "station_name": "Station Name",
        "borough": "Borough",
        "lines": "Lines",
        "total_outages": "Total Outages",
        "elevator_outages": "Elevator Outages",
        "escalator_outages": "Escalator Outages",
        "daily_ridership": "Daily Ridership",
        "friction_score": "Friction Score (Priority)"
    })

    # Create a Pandas Excel writer using XlsxWriter as the engine.
    writer = pd.ExcelWriter(filename, engine='xlsxwriter')
    
    # Write the dataframe data to XlsxWriter
    df.to_excel(writer, sheet_name='Action Report', index=False, startrow=2)
    
    # Get the xlsxwriter workbook and worksheet objects
    workbook  = writer.book
    worksheet = writer.sheets['Action Report']

    # --- Formatting Specifications --- 
    
    # 1. Header Format (Title)
    header_format = workbook.add_format({
        'bold': True,
        'font_size': 14,
        'font_color': '#FFFFFF',
        'bg_color': '#0039A6', # MTA Blue
        'align': 'center',
        'valign': 'vcenter'
    })
    
    # 2. Date Format
    date_format = workbook.add_format({
        'italic': True,
        'font_color': '#555555'
    })

    # 3. Column Header Format
    col_header_format = workbook.add_format({
        'bold': True,
        'bg_color': '#D3D3D3',
        'border': 1
    })
    
    # Write the title and date
    worksheet.merge_range('A1:I1', 'MTA Station Environment: Manager Action Report', header_format)
    worksheet.write('A2', f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M')}", date_format)

    # Set column widths
    worksheet.set_column('B:B', 30) # Station Name
    worksheet.set_column('D:D', 15) # Lines
    worksheet.set_column('H:H', 15) # Ridership
    worksheet.set_column('I:I', 20) # Friction Score

    # Overwrite column headers with formatting
    for col_num, value in enumerate(df.columns.values):
        worksheet.write(2, col_num, value, col_header_format)

    # 4. Conditional Formatting for "Friction Score" (Heatmap)
    # The higher the score, the redder the cell to alert the manager
    number_rows = len(df.index)
    worksheet.conditional_format(f'I4:I{number_rows+3}', {
        'type': '3_color_scale',
        'min_color': "#FFFFFF",
        'mid_color': "#FFEB9C",
        'max_color': "#FFC7CE",
        'min_type': 'min',
        'max_type': 'max'
    })
    
    # 5. Conditional formatting: highlight outright broken equipment > 0
    warning_format = workbook.add_format({'font_color': '#9C0006'})
    worksheet.conditional_format(f'E4:G{number_rows+3}', {
        'type': 'cell',
        'criteria': '>',
        'value': 0,
        'format': warning_format
    })

    writer.close()
    print(f"Report cleanly formatted and saved to {filename}")

if __name__ == "__main__":
    df = get_friction_data()
    create_excel_report(df)
