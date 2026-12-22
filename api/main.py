import os
import sys
import threading
from pathlib import Path
from typing import Optional

import joblib
import pandas as pd

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field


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
    REPORT_DIR
)


RISK_REPORT_PATH = REPORT_DIR / "risk_analysis.csv"

RISK_LEVELS = ("LOW", "MEDIUM", "HIGH")

SORT_COLUMNS = (
    "risk_score",
    "amount",
    "timestamp",
    "transaction_id"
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
    version="2.0.0"
)


# ============================================================
# CORS
# ============================================================

DEFAULT_ORIGINS = (
    "http://localhost:5173,"
    "http://127.0.0.1:5173,"
    "http://localhost:4173,"
    "http://127.0.0.1:4173"
)

ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        DEFAULT_ORIGINS
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# LOAD MODEL
# ============================================================

def load_model():

    global model

    try:

        model = joblib.load(
            MODEL_PATH
        )

    except Exception as error:

        print(
            f"Model loading error: {error}"
        )

        model = None


model = None

load_model()


# ============================================================
# DATA (reloaded automatically when the CSV changes)
# ============================================================

_data_lock = threading.Lock()

_data_cache = {
    "mtime": None,
    "df": pd.DataFrame()
}


def get_data() -> pd.DataFrame:

    try:

        mtime = RISK_REPORT_PATH.stat().st_mtime

    except OSError:

        return pd.DataFrame()

    with _data_lock:

        if _data_cache["mtime"] != mtime:

            try:

                _data_cache["df"] = pd.read_csv(
                    RISK_REPORT_PATH
                )

                _data_cache["mtime"] = mtime

            except Exception as error:

                print(
                    f"Dataset loading error: {error}"
                )

                return pd.DataFrame()

        return _data_cache["df"]


def require_data() -> pd.DataFrame:

    df = get_data()

    if df.empty:

        raise HTTPException(
            status_code=503,
            detail="Transaction dataset is not loaded."
        )

    return df


def to_records(df: pd.DataFrame) -> list:

    if df.empty:

        return []

    clean = df.astype(object).where(
        pd.notnull(df),
        None
    )

    return clean.to_dict(
        orient="records"
    )


# ============================================================
# REQUEST MODEL
# ============================================================

class TransactionRequest(BaseModel):

    amount: Optional[float] = Field(
        default=None,
        ge=0
    )

    country: Optional[str] = None

    device: Optional[str] = None

    channel: Optional[str] = None

    hour: Optional[int] = Field(
        default=None,
        ge=0,
        le=23
    )

    timestamp: Optional[str] = None

    num_items: Optional[int] = Field(
        default=None,
        ge=1
    )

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

    amount = transaction.get("amount")

    if amount is not None and amount >= 5000:

        reasons.append(
            "High transaction amount"
        )

    hour = transaction.get("hour")

    if transaction.get("is_night") == 1:

        reasons.append(
            "Transaction occurred during night hours"
        )

    elif hour is not None and (hour < 6 or hour >= 23):

        reasons.append(
            "Transaction occurred during unusual hours"
        )

    if transaction.get("is_weekend") == 1:

        reasons.append(
            "Transaction occurred on weekend"
        )

    if transaction.get("coupon_applied") == 1:

        reasons.append(
            "Coupon was applied"
        )

    device = str(
        transaction.get("device") or ""
    ).lower()

    if device in ("unknown", "other"):

        reasons.append(
            "Unusual device type"
        )

    channel = str(
        transaction.get("channel") or ""
    ).lower()

    if channel in ("unknown", "other"):

        reasons.append(
            "Unusual transaction channel"
        )

    if risk_score >= 70:

        reasons.append(
            "ML model estimates high fraud probability"
        )

    elif risk_score >= 30:

        reasons.append(
            "ML model estimates moderate fraud probability"
        )

    if not reasons:

        reasons.append(
            "No major risk indicators detected"
        )

    return reasons


# ============================================================
# FILTERING HELPERS
# ============================================================

def filter_transactions(
    df: pd.DataFrame,
    risk_level: Optional[str] = None,
    recommendation: Optional[str] = None,
    search: Optional[str] = None
) -> pd.DataFrame:

    if risk_level:

        level = risk_level.upper()

        if level not in RISK_LEVELS:

            raise HTTPException(
                status_code=400,
                detail=f"risk_level must be one of {', '.join(RISK_LEVELS)}."
            )

        if "risk_level" in df.columns:

            df = df[df["risk_level"] == level]

    if recommendation:

        if "recommendation" not in df.columns:

            raise HTTPException(
                status_code=400,
                detail="recommendation is not available in the dataset."
            )

        df = df[
            df["recommendation"]
            == recommendation.upper()
        ]

    if search and search.strip():

        needle = search.strip().lower()

        columns = [
            column
            for column in (
                "transaction_id",
                "user_id",
                "country",
                "device",
                "channel",
                "risk_level",
                "risk_reasons"
            )
            if column in df.columns
        ]

        mask = pd.Series(False, index=df.index)

        for column in columns:

            mask = mask | (
                df[column]
                .astype(str)
                .str.lower()
                .str.contains(needle, regex=False, na=False)
            )

        df = df[mask]

    return df


def sort_transactions(
    df: pd.DataFrame,
    sort: str,
    order: str
) -> pd.DataFrame:

    if sort not in SORT_COLUMNS or sort not in df.columns:

        return df

    return df.sort_values(
        sort,
        ascending=order.lower() == "asc",
        kind="stable"
    )


# ============================================================
# HEALTH ENDPOINT
# ============================================================

@app.get("/health")
def health_check():

    return {

        "status": "healthy",

        "model_loaded": model is not None,

        "data_loaded": not get_data().empty,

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

@app.get("/summary")
def get_summary():

    df = require_data()

    summary = {
        "total_transactions": len(df)
    }

    if "risk_level" in df.columns:

        summary["risk_distribution"] = (
            df["risk_level"]
            .value_counts()
            .to_dict()
        )

        summary["high_risk_transactions"] = int(
            (df["risk_level"] == "HIGH").sum()
        )

    if "recommendation" in df.columns:

        summary["recommendations"] = (
            df["recommendation"]
            .value_counts()
            .to_dict()
        )

    if "risk_score" in df.columns:

        summary["average_risk_score"] = round(
            float(df["risk_score"].mean()),
            2
        )

    if "amount" in df.columns:

        summary["total_amount"] = round(
            float(df["amount"].sum()),
            2
        )

        summary["average_amount"] = round(
            float(df["amount"].mean()),
            2
        )

    if "is_fraud" in df.columns:

        fraud_count = int(df["is_fraud"].sum())

        summary["fraud_transactions"] = fraud_count

        summary["fraud_rate"] = round(
            fraud_count / len(df) * 100,
            2
        )

    # Daily trend (last 30 days present in the dataset)
    if "timestamp" in df.columns and "risk_level" in df.columns:

        dates = pd.to_datetime(
            df["timestamp"],
            errors="coerce"
        ).dt.date

        trend_df = df.assign(_date=dates).dropna(
            subset=["_date"]
        )

        if not trend_df.empty:

            grouped = trend_df.groupby("_date").agg(
                transactions=("risk_level", "size"),
                high_risk=(
                    "risk_level",
                    lambda values: int((values == "HIGH").sum())
                )
            )

            grouped = grouped.sort_index().tail(30)

            summary["trend"] = [
                {
                    "date": str(date),
                    "transactions": int(row["transactions"]),
                    "high_risk": int(row["high_risk"])
                }
                for date, row in grouped.iterrows()
            ]

            summary["date_range"] = {
                "start": str(trend_df["_date"].min()),
                "end": str(trend_df["_date"].max())
            }

    return summary


# ============================================================
# ANALYTICS ENDPOINT
# ============================================================

def group_breakdown(
    df: pd.DataFrame,
    column: str
) -> list:

    if column not in df.columns:

        return []

    rows = []

    for value, group in df.groupby(
        column,
        dropna=False
    ):

        row = {
            "name": str(value),
            "transactions": int(len(group))
        }

        if "risk_level" in group.columns:

            row["high_risk"] = int(
                (group["risk_level"] == "HIGH").sum()
            )

        if "risk_score" in group.columns:

            row["average_risk_score"] = round(
                float(group["risk_score"].mean()),
                2
            )

        if "is_fraud" in group.columns:

            row["fraud_rate"] = round(
                float(group["is_fraud"].mean()) * 100,
                2
            )

        rows.append(row)

    return sorted(
        rows,
        key=lambda item: item["transactions"],
        reverse=True
    )


@app.get("/analytics")
def get_analytics():

    df = require_data()

    analytics = {

        "by_channel": group_breakdown(df, "channel"),

        "by_device": group_breakdown(df, "device"),

        "by_country": group_breakdown(df, "country")

    }

    if "risk_score" in df.columns:

        bins = list(range(0, 101, 10))

        buckets = pd.cut(
            df["risk_score"].clip(0, 100),
            bins=bins,
            include_lowest=True
        ).value_counts().sort_index()

        analytics["risk_histogram"] = [
            {
                "range": f"{int(interval.left)}-{int(interval.right)}",
                "transactions": int(count)
            }
            for interval, count in buckets.items()
        ]

    return analytics


# ============================================================
# METADATA (filter options + freshness)
# ============================================================

@app.get("/meta")
def get_meta():

    df = require_data()

    def unique_values(column):

        if column not in df.columns:

            return []

        return sorted(
            str(value)
            for value in df[column].dropna().unique()
        )

    meta = {
        "risk_levels": list(RISK_LEVELS),
        "recommendations": unique_values("recommendation"),
        "channels": unique_values("channel"),
        "devices": unique_values("device"),
        "countries": unique_values("country"),
        "models": {
            "available": model is not None
        }
    }

    try:

        meta["updated_at"] = pd.Timestamp(
            RISK_REPORT_PATH.stat().st_mtime,
            unit="s"
        ).isoformat()

    except OSError:

        meta["updated_at"] = None

    return meta


# ============================================================
# TRANSACTION LIST (filtered + paginated)
# ============================================================

@app.get("/transactions")
def get_transactions(

    limit: int = Query(
        default=20,
        ge=1,
        le=200
    ),

    offset: int = Query(
        default=0,
        ge=0
    ),

    risk_level: Optional[str] = None,

    recommendation: Optional[str] = None,

    search: Optional[str] = None,

    sort: str = Query(
        default="risk_score",
        description="One of: risk_score, amount, timestamp, transaction_id"
    ),

    order: str = Query(
        default="desc",
        pattern="^(asc|desc)$"
    )

):

    df = require_data()

    df = filter_transactions(
        df,
        risk_level=risk_level,
        recommendation=recommendation,
        search=search
    )

    total = len(df)

    df = sort_transactions(df, sort, order)

    page = df.iloc[offset:offset + limit]

    return {

        "total": total,

        "count": len(page),

        "offset": offset,

        "limit": limit,

        "transactions": to_records(page)

    }


# ============================================================
# SINGLE TRANSACTION
# ============================================================

@app.get("/transactions/{transaction_id}")
def get_transaction(transaction_id: str):

    df = require_data()

    if "transaction_id" not in df.columns:

        raise HTTPException(
            status_code=404,
            detail="Transaction IDs are not available in the dataset."
        )

    match = df[
        df["transaction_id"].astype(str) == transaction_id
    ]

    if match.empty:

        raise HTTPException(
            status_code=404,
            detail=f"Transaction {transaction_id} was not found."
        )

    return to_records(match)[0]


# ============================================================
# HIGH RISK TRANSACTIONS
# ============================================================

@app.get("/high-risk")
def get_high_risk(

    limit: int = Query(
        default=20,
        ge=1,
        le=500
    )

):

    df = require_data()

    if "risk_level" not in df.columns:

        raise HTTPException(
            status_code=503,
            detail="Risk level column not found."
        )

    df = df[df["risk_level"] == "HIGH"]

    df = sort_transactions(
        df,
        "risk_score",
        "desc"
    ).head(limit)

    return {

        "count": len(df),

        "transactions": to_records(df)

    }


# ============================================================
# SINGLE TRANSACTION PREDICTION
# ============================================================

def build_feature_frame(
    transaction: dict
) -> pd.DataFrame:

    values = dict(transaction)

    hour = values.pop("hour", None)

    timestamp = values.pop("timestamp", None)

    parsed = pd.to_datetime(
        timestamp,
        errors="coerce"
    ) if timestamp else None

    has_timestamp = parsed is not None and not pd.isna(parsed)

    if hour is None:

        hour = int(parsed.hour) if has_timestamp else 12

    values.setdefault("amount", 0.0)
    values.setdefault("num_items", 1)
    values.setdefault("coupon_applied", 0)
    values.setdefault("country", "Unknown")
    values.setdefault("device", "Unknown")
    values.setdefault("channel", "Unknown")

    values["transaction_hour"] = hour
    values.setdefault(
        "transaction_day",
        int(parsed.day) if has_timestamp else 1
    )
    values.setdefault(
        "transaction_month",
        int(parsed.month) if has_timestamp else 1
    )

    day_of_week = (
        int(parsed.dayofweek)
        if has_timestamp
        else 2
    )

    values["transaction_dayofweek"] = day_of_week
    values.setdefault("is_weekend", int(day_of_week >= 5))
    values.setdefault(
        "is_night",
        int(hour < 6 or hour >= 23)
    )

    expected = getattr(
        model,
        "feature_names_in_",
        None
    )

    if expected is not None:

        for column in expected:

            if column not in values:

                values[column] = 0

        return pd.DataFrame(
            [values]
        )[list(expected)]

    return pd.DataFrame([values])


@app.post("/predict")
def predict_transaction(
    transaction: TransactionRequest
):

    if model is None:

        raise HTTPException(
            status_code=503,
            detail=(
                "ML model is not loaded. Run "
                "python ml/train.py first."
            )
        )

    transaction_dict = transaction.model_dump(
        exclude_none=True
    )

    features = build_feature_frame(
        transaction_dict
    )

    try:

        probability = float(
            model.predict_proba(features)[0][1]
        )

    except Exception as error:

        raise HTTPException(
            status_code=400,
            detail=(
                "Prediction failed. "
                f"Error: {error}"
            )
        )

    risk_score = round(probability * 100, 2)

    risk_level = get_risk_level(risk_score)

    recommendation = get_recommendation(risk_level)

    # Normalise hour for the explanation engine
    explanation_input = dict(transaction_dict)

    if "hour" not in explanation_input and "timestamp" in explanation_input:

        parsed = pd.to_datetime(
            explanation_input["timestamp"],
            errors="coerce"
        )

        if not pd.isna(parsed):
            explanation_input["hour"] = int(parsed.hour)

    reasons = generate_reasons(
        explanation_input,
        risk_score
    )

    return {

        "fraud_probability": round(probability, 4),

        "risk_score": risk_score,

        "risk_level": risk_level,

        "recommendation": recommendation,

        "risk_reasons": reasons

    }
