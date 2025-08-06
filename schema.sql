-- schema.sql
CREATE TABLE IF NOT EXISTS watering_log (
    Log_ID INTEGER PRIMARY KEY AUTOINCREMENT,
    Timestamp DATETIME NOT NULL,
    Plant_Name TEXT NOT NULL,
    Plant_Location TEXT,
    Watered_By TEXT NOT NULL,
    Watering_Type TEXT DEFAULT 'Normal',
    Notes TEXT
);