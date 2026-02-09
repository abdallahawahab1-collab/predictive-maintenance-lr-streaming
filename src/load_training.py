import os
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()
engine = create_engine(os.getenv("DATABASE_URL"))

# load your generated training file
df = pd.read_csv("data/training_currents.csv")

print("✅ File loaded")
print("Shape:", df.shape)
print("Columns:", df.columns.tolist())

# clear table first (avoid duplicates if you rerun)
with engine.connect() as conn:
    conn.execute(text("TRUNCATE TABLE training_currents;"))
    conn.commit()

# upload to Neon
df.to_sql("training_currents", engine, if_exists="append", index=False)

print("✅ Training data uploaded to Neon database")
