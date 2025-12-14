import json
from pathlib import Path
from typing import Dict, Any

import pickle
import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

# ================= PATHS =================
APP_DIR = Path(__file__).resolve().parent

MODEL_PATH = APP_DIR / "model.pkl"
SCALER_PATH = APP_DIR / "scaler.pkl"
META_PATH = APP_DIR / "metadata.json"

app = FastAPI(title="Recommendation Service", version="1.0.0")

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ================= REQUEST SCHEMA =================
class PredictRequest(BaseModel):
    depression: float = Field(...)
    financial_stress: float = Field(...)
    academic_pressure: float = Field(...)
    suicidal_thoughts: float = Field(...)
    study_satisfaction: float = Field(...)
    sleep_duration: float = Field(...)
    dietary_habits: float = Field(...)

# ================= GLOBALS =================
model = None
scaler = None
meta: Dict[str, Any] = {}

# ================= LOAD ASSETS =================
def load_assets():
    global model, scaler, meta

    if not MODEL_PATH.exists():
        raise RuntimeError("model.pkl not found")
    if not SCALER_PATH.exists():
        raise RuntimeError("scaler.pkl not found")
    if not META_PATH.exists():
        raise RuntimeError("metadata.json not found")

    with open(MODEL_PATH, "rb") as f:
        model = pickle.load(f)

    with open(SCALER_PATH, "rb") as f:
        scaler = pickle.load(f)

    with open(META_PATH, "r", encoding="utf-8") as f:
        meta = json.load(f)

# ================= STARTUP =================
@app.on_event("startup")
def startup():
    load_assets()
    print("Model loaded")
    print("Scaler loaded")
    print("Metadata loaded")

# ================= UTILITIES =================
def build_dataframe(req: PredictRequest) -> pd.DataFrame:
    aliases = meta["input_aliases"]
    features = meta["features"]

    req_dict = req.model_dump()

    row = {
        aliases[key]: value
        for key, value in req_dict.items()
    }

    return pd.DataFrame([row], columns=features)


def cluster_to_group(cluster: int) -> str:
    return meta["cluster_to_group"].get(str(cluster), "Unknown")


def get_recommendations(group: str):
    return meta["recommendations"].get(
        group,
        ["No recommendations available."]
    )

# ================= ROUTES =================
@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/recommend")
def recommend(req: PredictRequest):
    try:
        df = build_dataframe(req)

        print("Incoming DF:\n", df)

        
        X_scaled = scaler.transform(df.to_numpy())

        print("Scaled shape:", X_scaled.shape)

        cluster = int(model.predict(X_scaled)[0])
        group = cluster_to_group(cluster)
        recommendations = get_recommendations(group)

        return {
            "cluster": cluster,
            "group": group,
            "recommendations": recommendations
        }

    except Exception as e:
        print(" BACKEND ERROR:", repr(e))
        raise HTTPException(status_code=500, detail=str(e))


