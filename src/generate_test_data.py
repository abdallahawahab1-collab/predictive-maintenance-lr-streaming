import os, json
import numpy as np
import pandas as pd

np.random.seed(123)

models = json.load(open("models/models.json"))
thr = json.load(open("models/thresholds.json"))

MinC = float(thr["MinC"])
MaxC = float(thr["MaxC"])
T = int(thr["T_seconds"])

# 1 row per second for 2000 seconds
t = np.arange(0, 2000)
data = {"time_s": t}

# baseline: regression line + noise
for i in range(1, 9):
    m = models[f"axis{i}"]["slope"]
    b = models[f"axis{i}"]["intercept"]
    noise = np.random.normal(0, 0.5, size=len(t))
    data[f"axis{i}"] = m * t + b + noise

df = pd.DataFrame(data)

# Inject sustained anomalies (must last >= T seconds)
df.loc[300:310, "axis3"] += (MinC * 1.3)   # ALERT-like, 11s
df.loc[900:915, "axis5"] += (MaxC * 1.6)   # ERROR-like, 16s
df.loc[1500:1510, "axis2"] += (MinC * 1.4) # ALERT-like, 11s

os.makedirs("data", exist_ok=True)
df.to_csv("data/test_stream.csv", index=False)

print("✅ Created: data/test_stream.csv")
print(f"Using MinC={MinC:.4f}, MaxC={MaxC:.4f}, T={T}s")
