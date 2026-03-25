import pandas as pd
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from datetime import datetime

def generate_mock_otp_data():
    """Generates mock On-Time Performance (OTP) and Delay data for the MTA lines."""
    # Simulated monthly performance data
    data = {
        "Line": ["1", "2", "3", "4", "5", "6", "7", "A", "C", "E", "F", "M"], 
        "OTP_Percentage": [85.2, 78.4, 82.1, 91.0, 75.3, 89.4, 95.1, 72.8, 80.5, 88.2, 79.1, 86.5]
    }
    df = pd.DataFrame(data)
    
    # Simulated top 3 delay categories for the worst performing lines
    delay_causes = {
        "A": ["Sick Passenger", "Switch Failure", "Signal Problems at High St"],
        "5": ["Track Work", "NYPD Investigation", "Door Malfunction"],
        "2": ["Signal Problems", "Train Traffic Ahead", "Brake Activation"],
        "F": ["Switch Failure", "Congestion", "Person on Tracks"]
    }
    return df, delay_causes

def create_bulletin():
    print("Fetching On-Time Performance Data...")
    df, delay_causes = generate_mock_otp_data()
    
    # Analytics: Isolate the bottom 3 performing lines
    print("Identifying systemic delays for Bottom 3 lines...")
    bottom_3 = df.sort_values("OTP_Percentage").head(3)
    
    # Create Official Word Document
    print("Drafting official NYCT Operations Bulletin...")
    doc = Document()
    
    # --- Formatting the Header ---
    title = doc.add_heading("NYCT Station Operations: Weekly Performance Bulletin", 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.add_paragraph(f"Date: {datetime.now().strftime('%B %d, %Y')}").alignment = WD_ALIGN_PARAGRAPH.RIGHT
    doc.add_paragraph("To: All Station Environment Managers & Field Operations Staff")
    doc.add_paragraph("From: Transit Management Analytics Team")
    doc.add_paragraph("_" * 60)
    
    # --- Section 1: The Data Insight ---
    doc.add_heading("1. System-Wide On-Time Performance (OTP) Alert", level=1)
    doc.add_paragraph(
        "The following subway lines require immediate operational review due to falling below "
        "the 80% OTP threshold for the current week. Customer-facing friction is heightened "
        "on these routes:"
    )
    
    # Iterate through our data and automatically write the paragraphs
    for idx, row in bottom_3.iterrows():
        line = row['Line']
        otp = row['OTP_Percentage']
        causes = delay_causes.get(line, ["Unknown operational issues"])
        
        p = doc.add_paragraph(style='List Bullet')
        p.add_run(f"Line {line} (OTP: {otp}%): ").bold = True
        p.add_run(f"Primary delay vectors identified as {', '.join(causes)}.")
        
    # --- Section 2: Recommended Actions ---
    doc.add_heading("2. Required Station Manager Actions", level=1)
    doc.add_paragraph("Based on these analytics, station staff along the affected lines must execute the following:")
    
    actions = [
        "Increase platform public address (PA) announcements regarding expected delays to mitigate customer frustration.",
        "Ensure all digital countdown clocks are functioning and accurately reflecting the ATC system.",
        "Deploy additional crowd-control personnel to major transfer hubs intersecting the affected lines during peak rush hours."
    ]
    for action in actions:
        doc.add_paragraph(action, style='List Number')
        
    doc.add_paragraph("\nEnd of Bulletin.")
    
    # Save the physical payload
    filename = "NYCT_Operations_Bulletin.docx"
    doc.save(filename)
    print(f"Success! Bulletin generated and saved to: {filename}")

if __name__ == "__main__":
    create_bulletin()
