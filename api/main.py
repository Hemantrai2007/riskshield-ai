import sys
from pathlib import Path
from typing import Optional

import joblib
import pandas as pd

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel


# ============================================================
# PROJECT PATH
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

ML_DIRECTORY = PROJECT_ROOT / "ml"

sys.path.append(
    str(ML_DIRECTORY)
)


# ============================================================
# IMPORT PROJECT CONFIG
# ============================================================

from config import (
    MODEL_PATH,
    PROCESSED_DATA_PATH,
    REPORT_DIR
)


# ============================================================
# FASTAPI APPLICATION
# ============================================================

app = FastAPI(
    title="RiskShield AI",
    description=(
        "AI-powered transaction risk analysis and "
        "fraud detection API."
    ),
    version="1.0.0"
)


# ============================================================
# CORS
# ============================================================

app.add_middleware(
    CORSMiddleware,

    allow_origins=["*"],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"],
)


# ============================================================
# LOAD MODEL
# ============================================================

try:

    model = joblib.load(
        MODEL_PATH
    )

    MODEL_LOADED = True

except Exception as error:

    print(
        f"Model loading error: {error}"
    )

    model = None

    MODEL_LOADED = False


# ============================================================
# LOAD DATA
# ============================================================

try:

    RISK_REPORT_PATH = (
        REPORT_DIR /
        "risk_analysis.csv"
    )

    transactions_df = pd.read_csv(
        RISK_REPORT_PATH
    )

    DATA_LOADED = True

except Exception as error:

    print(
        f"Dataset loading error: {error}"
    )

    transactions_df = pd.DataFrame()

    DATA_LOADED = False


# ============================================================
# REQUEST MODEL
# ============================================================

class TransactionRequest(BaseModel):

    amount: Optional[float] = None

    country: Optional[str] = None

    device: Optional[str] = None

    channel: Optional[str] = None

    hour: Optional[int] = None

    is_night: Optional[int] = None

    is_weekend: Optional[int] = None

    coupon_applied: Optional[int] = None


# ============================================================
# RISK LEVEL
# ============================================================

def get_risk_level(
    risk_score: float
):

    if risk_score < 30:

        return "LOW"

    elif risk_score < 70:

        return "MEDIUM"

    return "HIGH"


# ============================================================
# RECOMMENDATION
# ============================================================

def get_recommendation(
    risk_level: str
):

    if risk_level == "LOW":

        return "APPROVE"

    elif risk_level == "MEDIUM":

        return "MONITOR"

    return "MANUAL_REVIEW"


# ============================================================
# RISK REASONS
# ============================================================

def generate_reasons(
    transaction: dict,
    risk_score: float
):

    reasons = []

    # --------------------------------------------------------
    # Amount
    # --------------------------------------------------------

    if transaction.get("amount") is not None:

        if transaction["amount"] >= 5000:

            reasons.append(
                "High transaction amount"
            )

    # --------------------------------------------------------
    # Night
    # --------------------------------------------------------

    if transaction.get("is_night") == 1:

        reasons.append(
            "Transaction occurred during night hours"
        )

    elif transaction.get("hour") is not None:

        hour = transaction["hour"]

        if hour < 6 or hour >= 23:

            reasons.append(
                "Transaction occurred during unusual hours"
            )

    # --------------------------------------------------------
    # Weekend
    # --------------------------------------------------------

    if transaction.get("is_weekend") == 1:

        reasons.append(
            "Transaction occurred on weekend"
        )

    # --------------------------------------------------------
    # Coupon
    # --------------------------------------------------------

    if transaction.get("coupon_applied") == 1:

        reasons.append(
            "Coupon was applied"
        )

    # --------------------------------------------------------
    # Device
    # --------------------------------------------------------

    if transaction.get("device"):

        device = str(
            transaction["device"]
        ).lower()

        if device in [
            "unknown",
            "other"
        ]:

            reasons.append(
                "Unusual device type"
            )

    # --------------------------------------------------------
    # Channel
    # --------------------------------------------------------

    if transaction.get("channel"):

        channel = str(
            transaction["channel"]
        ).lower()

        if channel in [
            "unknown",
            "other"
        ]:

            reasons.append(
                "Unusual transaction channel"
            )

    # --------------------------------------------------------
    # ML result
    # --------------------------------------------------------

    if risk_score >= 70:

        reasons.append(
            "ML model estimates high fraud probability"
        )

    elif risk_score >= 30:

        reasons.append(
            "ML model estimates moderate fraud probability"
        )

    # --------------------------------------------------------
    # Default
    # --------------------------------------------------------

    if not reasons:

        reasons.append(
            "No major risk indicators detected"
        )

    return reasons


# ============================================================
# HEALTH ENDPOINT
# ============================================================

@app.get(
    "/health"
)
def health_check():

    return {

        "status": "healthy",

        "model_loaded": MODEL_LOADED,

        "data_loaded": DATA_LOADED,

        "service": "RiskShield AI"

    }


# ============================================================
# ROOT ENDPOINT
# ============================================================

@app.get("/")
def root():

    return {

        "message": "Welcome to RiskShield AI",

        "description": (
            "AI-powered transaction risk "
            "analysis system"
        ),

        "docs": "/docs",

        "health": "/health"

    }


# ============================================================
# SUMMARY ENDPOINT
# ============================================================

@app.get(
    "/summary"
)
def get_summary():

    if transactions_df.empty:

        raise HTTPException(
            status_code=500,
            detail="Transaction dataset is not loaded."
        )

    total = len(
        transactions_df
    )

    summary = {

        "total_transactions": total

    }

    # --------------------------------------------------------
    # Risk distribution
    # --------------------------------------------------------

    if "risk_level" in transactions_df.columns:

        risk_counts = (
            transactions_df[
                "risk_level"
            ]
            .value_counts()
            .to_dict()
        )

        summary[
            "risk_distribution"
        ] = risk_counts

    # --------------------------------------------------------
    # Recommendations
    # --------------------------------------------------------

    if "recommendation" in transactions_df.columns:

        recommendations = (
            transactions_df[
                "recommendation"
            ]
            .value_counts()
            .to_dict()
        )

        summary[
            "recommendations"
        ] = recommendations

    # --------------------------------------------------------
    # Average risk
    # --------------------------------------------------------

    if "risk_score" in transactions_df.columns:

        summary[
            "average_risk_score"
        ] = round(
            float(
                transactions_df[
                    "risk_score"
                ].mean()
            ),
            2
        )

    # --------------------------------------------------------
    # High-risk count
    # --------------------------------------------------------

    if "risk_level" in transactions_df.columns:

        summary[
            "high_risk_transactions"
        ] = int(
            (
                transactions_df[
                    "risk_level"
                ] == "HIGH"
            ).sum()
        )

    return summary


# ============================================================
# TRANSACTION LIST
# ============================================================

@app.get(
    "/transactions"
)
def get_transactions(

    limit: int = Query(
        default=20,
        ge=1,
        le=500
    ),

    risk_level: Optional[str] = None

):

    if transactions_df.empty:

        raise HTTPException(
            status_code=500,
            detail="Transaction dataset is not loaded."
        )

    df = transactions_df.copy()

    # --------------------------------------------------------
    # Filter by risk
    # --------------------------------------------------------

    if risk_level:

        risk_level = risk_level.upper()

        if "risk_level" in df.columns:

            df = df[
                df[
                    "risk_level"
                ] == risk_level
            ]

    # --------------------------------------------------------
    # Sort high risk first
    # --------------------------------------------------------

    if "risk_score" in df.columns:

        df = df.sort_values(
            "risk_score",
            ascending=False
        )

    # --------------------------------------------------------
    # Limit records
    # --------------------------------------------------------

    df = df.head(
        limit
    )

    # --------------------------------------------------------
    # Convert NaN values
    # --------------------------------------------------------

    df = df.where(
        pd.notnull(df),
        None
    )

    return {

        "count": len(df),

        "transactions":
            df.to_dict(
                orient="records"
            )

    }


# ============================================================
# HIGH RISK TRANSACTIONS
# ============================================================

@app.get(
    "/high-risk"
)
def get_high_risk(

    limit: int = Query(
        default=20,
        ge=1,
        le=500
    )

):

    if transactions_df.empty:

        raise HTTPException(
            status_code=500,
            detail="Transaction dataset is not loaded."
        )

    if "risk_level" not in transactions_df.columns:

        raise HTTPException(
            status_code=500,
            detail="Risk level column not found."
        )

    df = transactions_df[
        transactions_df[
            "risk_level"
        ] == "HIGH"
    ]

    if "risk_score" in df.columns:

        df = df.sort_values(
            "risk_score",
            ascending=False
        )

    df = df.head(
        limit
    )

    df = df.where(
        pd.notnull(df),
        None
    )

    return {

        "count": len(df),

        "transactions":
            df.to_dict(
                orient="records"
            )

    }


# ============================================================
# SINGLE TRANSACTION PREDICTION
# ============================================================

@app.post(
    "/predict"
)
def predict_transaction(
    transaction: TransactionRequest
):

    if model is None:

        raise HTTPException(
            status_code=500,
            detail="ML model is not loaded."
        )

    # --------------------------------------------------------
    # Convert request to dictionary
    # --------------------------------------------------------

    transaction_dict = (
        transaction
        .model_dump(
            exclude_none=True
        )
    )

    # --------------------------------------------------------
    # Convert to DataFrame
    # --------------------------------------------------------

    transaction_df = pd.DataFrame(
        [transaction_dict]
    )

    # --------------------------------------------------------
    # Remove columns that weren't model features
    # --------------------------------------------------------

    remove_columns = [
        "is_fraud",
        "transaction_id",
        "user_id",
        "timestamp"
    ]

    remove_columns = [
        column
        for column in remove_columns
        if column in transaction_df.columns
    ]

    features = transaction_df.drop(
        columns=remove_columns
    )

    # --------------------------------------------------------
    # Prediction
    # --------------------------------------------------------

    try:

        probability = (
            model.predict_proba(
                features
            )[0][1]
        )

    except Exception as error:

        raise HTTPException(
            status_code=400,
            detail=(
                "Prediction failed. "
                f"Make sure the transaction contains "
                f"the required model features. "
                f"Error: {error}"
            )
        )

    # --------------------------------------------------------
    # Risk score
    # --------------------------------------------------------

    risk_score = round(
        float(
            probability * 100
        ),
        2
    )

    risk_level = get_risk_level(
        risk_score
    )

    recommendation = get_recommendation(
        risk_level
    )

    reasons = generate_reasons(
        transaction_dict,
        risk_score
    )

    # --------------------------------------------------------
    # Response
    # --------------------------------------------------------

    return {

        "fraud_probability": round(
            float(probability),
            4
        ),

        "risk_score": risk_score,

        "risk_level": risk_level,

        "recommendation": recommendation,

        "risk_reasons": reasons

    }