import numpy as np
import pandas as pd
import os

np.random.seed(42)

# simulate 4000 seconds
t = np.arange(0, 4000)

data = {"time_s": t}

# create 8 axes with different trends + noise
for i in range(1, 9):
    slope = np.random.uniform(0.002, 0.02)
    intercept = np.random.uniform(5, 20)
    noise = np.random.normal(0, 0.5, size=len(t))
    data[f"axis{i}"] = slope * t + intercept + noise

df = pd.DataFrame(data)

os.makedirs("data", exist_ok=True)
df.to_csv("data/training_currents.csv", index=False)

print("✅ Training dataset generated: data/training_currents.csv")
