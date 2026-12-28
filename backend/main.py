from pathlib import Path
from typing import Optional

import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict


APP_DIR = Path(__file__).resolve().parent
MODEL_PATH = APP_DIR / "models" / "stress_model.pkl"
SCORE_MODEL_PATH = APP_DIR / "models" / "stress_score_model.pkl"

app = FastAPI(title="StressGuard ML API")
model = joblib.load(MODEL_PATH)
score_model = joblib.load(SCORE_MODEL_PATH)


class StressInput(BaseModel):
    model_config = ConfigDict(extra="ignore")

    age: int
    occupation: str
    sleep_hours: float
    sleep_quality: Optional[float] = None
    working_hours: float
    exercise_time_min: Optional[float] = None
    screen_time_hours: float
    social_media_hours: Optional[float] = None
    meals_skipped: int
    diet_quality: Optional[str] = None
    substance_taken: str
    mood: int
    anxiety: int
    emotion: str
    physical_symptom: str
    bedtime_hour_numeric: float
    sleep_latency_min: float
    night_wakeups: int
    energy: int
    concentration: int
    irritability: int
    feeling_overwhelmed: int
    deadlines_this_week: int
    workload_vs_capacity: int
    social_interaction_hours: float
    loneliness: int
    sleep_debt_hours: float
    workload_ratio: float


@app.get("/")
def home():
    return {"message": "StressGuard ML API is running"}


@app.post("/predict")
def predict(data: StressInput):
    input_data = pd.DataFrame(
        [data.model_dump()],
        columns=list(model.feature_names_in_),
    )
    prediction = str(model.predict(input_data)[0])
    stress_score = float(score_model.predict(input_data)[0])

    return {
        "stress_level": prediction,
        "stress_score": round(stress_score, 2),
    }
