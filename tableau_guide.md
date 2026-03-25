# Tableau Integration Guide: MTA Station Environment 360

This guide explains how to connect Tableau to your Supabase PostgreSQL database and build the visual dashboard, directly hitting the "visualization tools and spatial analysis" requirement of the job description.

## 1. Connecting Tableau to Data

Because you are using the free **Tableau Public** edition, direct PostgreSQL database connections are restricted. To solve this, we will use the CSV file that our pipeline automatically generates!

1. Open **Tableau Public** on your Mac.
2. Under "Connect -> To a File", select **Text file**.
3. Navigate to your project folder (`/Users/arthpatel/Desktop/antigravity-projects/mta`) and select the `tableau_export_friction_data.csv` file that I just generated for you!

## 2. Setting Up the Data Source
1. Tableau will open the Data Source pane and automatically display your data.
2. Tableau will automatically detect the `latitude` and `longitude` fields as geographic roles (if not, right-click -> Geographic Role -> Latitude/Longitude).
3. If you want to perform advanced PostGIS spatial mapping, you can use the Custom SQL feature to query the `geom` column, but Tableau natively handles point data perfectly just using Lat/Long.

## 3. Creating the "Manager's Field Deployment" Map

1. Open a new Sheet.
2. Double-click the `latitude` and `longitude` measures to generate a map.
3. Drag `station_name` to the **Detail** shelf so each station becomes a point.
4. Drag `friction_score` to the **Color** shelf.
   - Click Color -> Edit Colors.
   - Choose a diverging color palette (e.g., Red-Green Diverging, reversed) so high friction scores are Red.
5. Drag `total_outages` and `daily_ridership` to the **Tooltip** shelf to show them when hovering.
6. Create a Calculated Field called `Critical Status` with this formula:
   ```tableau
   IF [friction_score] > 15 THEN "Critical Attention - Dispatch Manager"
   ELSEIF [total_outages] > 0 THEN "Equipment Outage - Monitor"
   ELSE "Nominal"
   END
   ```
7. Drag this `Critical Status` to the **Shape** shelf to visually distinguish broken stations from healthy ones.

## 4. Building the Dashboard
1. Create a KPI Ban (Big Ass Number) sheet showing the total number of Broken Elevators/Escalators system-wide today.
2. Create a Bar Chart showing the Top 10 Stations by Friction Score.
3. Assemble the Map, the Bar Chart, and the KPIs into a unified Dashboard.
4. Add a Filter on `borough` and `lines` so a manager, for example, assigned to the Lexington Ave Line (4,5,6) in Manhattan, can filter the entire dashboard to their jurisdiction.

This setup mirrors EXACTLY what the MTA Station Environment team handles.
