import os, json
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()
engine = create_engine(os.getenv("DATABASE_URL"))

models = json.load(open("models/models.json"))
thr = json.load(open("models/thresholds.json"))

MinC = float(thr["MinC"])
MaxC = float(thr["MaxC"])
T = int(thr["T_seconds"])

df = pd.read_csv("data/test_stream.csv")

# Clear old run (avoids duplicates)
with engine.connect() as conn:
    conn.execute(text("TRUNCATE TABLE stream_currents;"))
    conn.execute(text("TRUNCATE TABLE events;"))
    conn.commit()

state = {i: "NONE" for i in range(1, 9)}      # NONE / ALERT / ERROR
start_time = {i: None for i in range(1, 9)}
max_res_seen = {i: None for i in range(1, 9)}

events_out = []

def close_event(axis, end_t):
    mode = state[axis]
    st = start_time[axis]
    if mode in ("ALERT", "ERROR") and st is not None:
        duration = end_t - st
        if duration >= T:
            max_r = float(max_res_seen[axis]) if max_res_seen[axis] is not None else None
            threshold_used = MaxC if mode == "ERROR" else MinC

            with engine.connect() as conn:
                conn.execute(
                    text("""
                        INSERT INTO events(event_type, axis, start_time_s, end_time_s, duration_s, max_residual, threshold_used)
                        VALUES(:etype, :axis, :st, :et, :dur, :maxr, :thr)
                    """),
                    {
                        "etype": mode,
                        "axis": axis,
                        "st": float(st),
                        "et": float(end_t),
                        "dur": float(duration),
                        "maxr": max_r,
                        "thr": float(threshold_used),
                    }
                )
                conn.commit()

            events_out.append([mode, axis, st, end_t, duration, max_r, threshold_used])

    state[axis] = "NONE"
    start_time[axis] = None
    max_res_seen[axis] = None


print(f"Streaming {len(df)} rows... MinC={MinC:.4f}, MaxC={MaxC:.4f}, T={T}s")

for _, row in df.iterrows():
    t = float(row["time_s"])

    # Simulate stream insertion into DB
    with engine.connect() as conn:
        conn.execute(
            text("""
                INSERT INTO stream_currents(time_s, axis1, axis2, axis3, axis4, axis5, axis6, axis7, axis8)
                VALUES(:time_s, :a1, :a2, :a3, :a4, :a5, :a6, :a7, :a8)
            """),
            {
                "time_s": t,
                "a1": float(row["axis1"]), "a2": float(row["axis2"]), "a3": float(row["axis3"]), "a4": float(row["axis4"]),
                "a5": float(row["axis5"]), "a6": float(row["axis6"]), "a7": float(row["axis7"]), "a8": float(row["axis8"]),
            }
        )
        conn.commit()

    # Detect anomalies per axis
    for axis in range(1, 9):
        m = models[f"axis{axis}"]["slope"]
        b = models[f"axis{axis}"]["intercept"]
        y = float(row[f"axis{axis}"])
        pred = m * t + b
        res = y - pred

        if res >= MaxC:
            desired = "ERROR"
        elif res >= MinC:
            desired = "ALERT"
        else:
            desired = "NONE"

        current = state[axis]

        if desired != current:
            close_event(axis, t)
            if desired in ("ALERT", "ERROR"):
                state[axis] = desired
                start_time[axis] = t
                max_res_seen[axis] = res
        else:
            if desired in ("ALERT", "ERROR"):
                if max_res_seen[axis] is None or res > max_res_seen[axis]:
                    max_res_seen[axis] = res

# Close any open events at end
end_t = float(df["time_s"].iloc[-1])
for axis in range(1, 9):
    close_event(axis, end_t)

events_df = pd.DataFrame(
    events_out,
    columns=["event_type","axis","start_time_s","end_time_s","duration_s","max_residual","threshold_used"]
)

os.makedirs("data", exist_ok=True)
events_df.to_csv("data/events_log.csv", index=False)

print("✅ Done.")
print(f"✅ Events logged: {len(events_df)}")
print("✅ Saved: data/events_log.csv")
