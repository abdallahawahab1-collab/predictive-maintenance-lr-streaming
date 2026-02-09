import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# Load variables from .env
load_dotenv()

db_url = os.getenv("DATABASE_URL")

if not db_url:
    raise ValueError("DATABASE_URL not found in .env file")

print("Connecting to database...")
engine = create_engine(db_url)

sql = """
CREATE TABLE IF NOT EXISTS training_currents(
    time_s DOUBLE PRECISION,
    axis1 DOUBLE PRECISION,
    axis2 DOUBLE PRECISION,
    axis3 DOUBLE PRECISION,
    axis4 DOUBLE PRECISION,
    axis5 DOUBLE PRECISION,
    axis6 DOUBLE PRECISION,
    axis7 DOUBLE PRECISION,
    axis8 DOUBLE PRECISION
);

CREATE TABLE IF NOT EXISTS stream_currents(
    time_s DOUBLE PRECISION,
    axis1 DOUBLE PRECISION,
    axis2 DOUBLE PRECISION,
    axis3 DOUBLE PRECISION,
    axis4 DOUBLE PRECISION,
    axis5 DOUBLE PRECISION,
    axis6 DOUBLE PRECISION,
    axis7 DOUBLE PRECISION,
    axis8 DOUBLE PRECISION
);

CREATE TABLE IF NOT EXISTS events(
    event_type TEXT,
    axis INT,
    start_time_s DOUBLE PRECISION,
    end_time_s DOUBLE PRECISION,
    duration_s DOUBLE PRECISION,
    max_residual DOUBLE PRECISION,
    threshold_used DOUBLE PRECISION,
    created_at TIMESTAMP DEFAULT NOW()
);
"""

with engine.connect() as conn:
    conn.execute(text(sql))
    conn.commit()

print("✅ Connected successfully")
print("✅ Tables created")
