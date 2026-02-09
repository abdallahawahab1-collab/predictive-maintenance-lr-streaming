import os, json
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sklearn.linear_model import LinearRegression

load_dotenv()
engine = create_engine(os.getenv("DATABASE_URL"))

# Read training data FROM DB (required by rubric)
df = pd.read_sql("SELECT * FROM training_currents ORDER BY time_s", engine)

X = df[["time_s"]]
models = {}

for i in range(1, 9):
    y = df[f"axis{i}"]

    lr = LinearRegression()
    lr.fit(X, y)

    models[f"axis{i}"] = {
        "slope": float(lr.coef_[0]),
        "intercept": float(lr.intercept_)
    }

os.makedirs("models", exist_ok=True)
with open("models/models.json", "w") as f:
    json.dump(models, f, indent=2)

print("✅ Trained 8 models and saved to models/models.json")
print(json.dumps(models, indent=2))
