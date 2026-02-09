# Streaming Predictive Maintenance with Linear Regression Alerts

## Project Summary

This project implements a predictive maintenance pipeline using streaming industrial current data.  
Eight univariate Linear Regression models (Time → Axis1..Axis8) are trained using data stored in a Neon PostgreSQL database.  
Synthetic streaming test data is then processed in near real time, and Alert/Error events are triggered when current values deviate significantly and persistently from their expected regression values.

The system demonstrates how regression residuals and sustained deviation thresholds can be used for early anomaly detection in a predictive maintenance scenario.

---

## Technologies Used

- Python
- PostgreSQL (Neon.tech)
- SQLAlchemy
- scikit-learn
- pandas, numpy
- matplotlib
- Jupyter Notebook

---

## Repository Structure

- `src/` — Python scripts (database setup, model training, streaming detection)
- `notebooks/` — residual analysis and visualization notebooks
- `data/` — generated training data, streaming test data, and event logs
- `models/` — saved regression parameters and thresholds
- `images/` — screenshots of plots and results

---

## Database Integration

The system connects to a Neon PostgreSQL database using SQLAlchemy.

Tables created and used:

- `training_currents` — regression training data
- `stream_currents` — simulated streaming inserts
- `events` — detected Alert/Error events

Training and streaming data are inserted and queried directly from the database as required by the assignment.

---

## Model Training

Eight independent univariate Linear Regression models were trained:

  

  axis_value = slope × time_s + intercept


Each axis (#1–#8) has its own slope and intercept learned from database training data.

Saved in:



models/models.json


These models are later used to predict expected current during streaming and compute residuals.

---

## Residual Analysis & Threshold Discovery

Residual definition:



residual = observed − predicted


Residuals were computed across all axes using training data. Their statistical distribution was analyzed using histograms and time-series plots.

Thresholds were selected using percentiles:

- **MinC (Alert)** = 0.8241 → 95th percentile  
- **MaxC (Error)** = 1.1600 → 99th percentile  
- **T (persistence window)** = 5 seconds

Screenshots:

- `images/residual_hist.png`
- `images/residual_time_axis5.png`

---

### Threshold Justification

Thresholds were selected using a data-driven approach based on regression residuals from the training dataset.  
The 95th percentile was used for MinC to represent early abnormal deviation, while the 99th percentile was used for MaxC to represent rare and critical deviation.

Residual plots show that most noise spikes last only 1–2 seconds. Therefore, a persistence window of T = 5 seconds was chosen to reduce false positives while still detecting sustained abnormal behavior. This aligns with predictive maintenance principles where sustained deviation is more meaningful than isolated spikes.

Thresholds are saved in:



models/thresholds.json


---

## Streaming Simulation & Detection Rules

Synthetic streaming test data is generated using:

- trained regression slopes/intercepts
- realistic Gaussian noise
- injected sustained anomaly segments

Detection rules:

- **Alert:** residual ≥ MinC for ≥ 5 seconds continuously
- **Error:** residual ≥ MaxC for ≥ 5 seconds continuously

Streaming rows are inserted into the database one-by-one and evaluated immediately.

Events are logged to:

- Neon table: `events`
- CSV file: `data/events_log.csv`

Example detected event:

- ERROR on axis 5  
- duration: 12 seconds  
- max residual ≈ 3.20  

---

## Visualization

Plots include:

- regression lines with streaming data
- residual distributions
- threshold markers
- alert/error time windows

Example overlay plot:

- `images/axis5_event_overlay.png`

These plots visually confirm threshold behavior and detection correctness.

---

## Setup Instructions

Create virtual environment:



python -m venv venv
.\venv\Scripts\Activate.ps1


Install dependencies:



pip install -r requirements.txt


Create `.env` file in project root:



DATABASE_URL=postgresql+psycopg2://USER:PASSWORD@HOST/DATABASE?sslmode=require


---

## Run Full Pipeline



python src/db_setup.py
python src/generate_training_data.py
python src/load_training.py
python src/train_models.py

Run notebook:

notebooks/01_residuals_and_thresholds.ipynb

python src/generate_test_data.py
python src/stream_and_detect.py


---

## Results

- Regression models trained from database data
- Residual statistics computed and visualized
- Data-driven thresholds derived and justified
- Synthetic streaming data generated
- Sustained anomaly segments correctly detected
- Alert/Error events stored in database and CSV logs
- Visualization confirms detection behavior

The pipeline is fully reproducible and aligns with predictive maintenance anomaly detection principles.
