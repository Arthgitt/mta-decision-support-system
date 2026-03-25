-- Enable PostGIS extension for spatial mapping
CREATE EXTENSION IF NOT EXISTS postgis;

-- 1. Stations Table (The core dimension table)
CREATE TABLE IF NOT EXISTS stations (
    station_id VARCHAR(50) PRIMARY KEY,
    complex_id VARCHAR(50),
    station_name VARCHAR(150) NOT NULL,
    borough VARCHAR(50),
    lines VARCHAR(50),
    latitude NUMERIC(10, 6),
    longitude NUMERIC(10, 6),
    geom GEOMETRY(Point, 4326), -- PostGIS spatial column for Tableau mapping
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Index for spatial queries
CREATE INDEX IF NOT EXISTS idx_stations_geom ON stations USING GIST (geom);

-- 2. Equipment Status Table (Elevators & Escalators)
CREATE TABLE IF NOT EXISTS equipment_status (
    equipment_id VARCHAR(50) PRIMARY KEY,
    station_id VARCHAR(50) REFERENCES stations(station_id),
    equipment_type VARCHAR(50), -- 'Elevator' or 'Escalator'
    serving VARCHAR(150),
    is_active BOOLEAN,
    outage_status VARCHAR(100),
    estimated_return_to_service TIMESTAMP,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_equip_station ON equipment_status(station_id);

-- 3. Ridership Table (Fact table)
CREATE TABLE IF NOT EXISTS daily_ridership (
    id SERIAL PRIMARY KEY,
    station_id VARCHAR(50) REFERENCES stations(station_id),
    date DATE NOT NULL,
    total_entries INT DEFAULT 0,
    total_exits INT DEFAULT 0,
    UNIQUE(station_id, date)
);

CREATE INDEX IF NOT EXISTS idx_ridership_date ON daily_ridership(date);

-- 4. Analytical View for Tableau (The 'Friction' Dataset)
-- This view joins ridership and equipment outages to calculate an environmental "Friction Score"
CREATE OR REPLACE VIEW v_station_friction_daily AS
WITH EquipOutages AS (
    SELECT 
        station_id,
        COUNT(*) as total_outages,
        SUM(CASE WHEN equipment_type = 'Elevator' THEN 1 ELSE 0 END) as elevator_outages,
        SUM(CASE WHEN equipment_type = 'Escalator' THEN 1 ELSE 0 END) as escalator_outages
    FROM equipment_status
    WHERE is_active = FALSE
    GROUP BY station_id
),
RecentRidership AS (
    -- Get the most recent ridership data per station
    SELECT 
        station_id, 
        total_entries,
        date
    FROM daily_ridership
    WHERE date = (SELECT MAX(date) FROM daily_ridership)
)
SELECT 
    s.station_id,
    s.station_name,
    s.borough,
    s.lines,
    s.latitude,
    s.longitude,
    COALESCE(e.total_outages, 0) AS total_outages,
    COALESCE(e.elevator_outages, 0) AS elevator_outages,
    COALESCE(e.escalator_outages, 0) AS escalator_outages,
    COALESCE(r.total_entries, 0) AS daily_ridership,
    r.date as ridership_date,
    -- Custom MTA Friction Score Algorithm
    -- More broken equipment at higher-traffic stations = higher friction = needs faster maintenance.
    CASE 
        WHEN COALESCE(r.total_entries, 0) > 0 
        THEN (COALESCE(e.total_outages, 0) * 10000.0) / LN(r.total_entries + 1)
        ELSE 0 
    END AS friction_score
FROM 
    stations s
LEFT JOIN EquipOutages e ON s.station_id = e.station_id
LEFT JOIN RecentRidership r ON s.station_id = r.station_id;
