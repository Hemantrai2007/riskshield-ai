import sys
from pathlib import Path

import joblib
import pandas as pd


# ============================================================
# PROJECT PATH
# ============================================================

CURRENT_DIR = Path(__file__).resolve().parent

sys.path.append(
    str(CURRENT_DIR)
)


from config import (
    MODEL_PATH,
    PROCESSED_DATA_PATH
)


# ============================================================
# LOAD MODEL
# ============================================================

def load_model():

    if not MODEL_PATH.exists():

        raise FileNotFoundError(
            "Trained model not found.\n"
            "Run this first:\n"
            "python ml\\train.py"
        )

    return joblib.load(
        MODEL_PATH
    )


# ============================================================
# LOAD DATA
# ============================================================

def load_data():

    if not PROCESSED_DATA_PATH.exists():

        raise FileNotFoundError(
            "Processed dataset not found."
        )

    if PROCESSED_DATA_PATH.is_dir():
        raise IsADirectoryError(
            f"Expected a CSV file but found a directory: {PROCESSED_DATA_PATH}. "
            "Check that the processed dataset path is a file, not a folder."
        )

    try:
        return pd.read_csv(
            PROCESSED_DATA_PATH
        )
    except PermissionError as exc:
        raise PermissionError(
            f"Permission denied while reading: {PROCESSED_DATA_PATH}. "
            "The path may be a directory instead of a file."
        ) from exc


# ============================================================
# GET RISK LEVEL
# ============================================================

def get_risk_level(
    risk_score
):

    if risk_score < 30:

        return "LOW"

    elif risk_score < 70:

        return "MEDIUM"

    else:

        return "HIGH"


# ============================================================
# GET RECOMMENDATION
# ============================================================

def get_recommendation(
    risk_level
):

    if risk_level == "LOW":

        return "APPROVE"

    elif risk_level == "MEDIUM":

        return "MONITOR"

    else:

        return "MANUAL_REVIEW"


# ============================================================
# PREDICT TRANSACTION
# ============================================================

def predict_transaction(
    model,
    transaction
):

    transaction_df = pd.DataFrame(
        [transaction]
    )

    # Remove columns that were not used during training
    columns_to_remove = [
        "is_fraud",
        "transaction_id",
        "user_id",
        "timestamp"
    ]

    columns_to_remove = [
        column
        for column in columns_to_remove
        if column in transaction_df.columns
    ]

    transaction_features = (
        transaction_df.drop(
            columns=columns_to_remove
        )
    )

    probability = (
        model.predict_proba(
            transaction_features
        )[0][1]
    )

    risk_score = round(
        probability * 100,
        2
    )

    risk_level = get_risk_level(
        risk_score
    )

    recommendation = get_recommendation(
        risk_level
    )

    return {
        "fraud_probability": round(
            probability,
            4
        ),
        "risk_score": risk_score,
        "risk_level": risk_level,
        "recommendation": recommendation
    }


# ============================================================
# MAIN
# ============================================================

def main():

    print(
        "\n" + "=" * 60
    )

    print(
        "RISKSHIELD AI - TRANSACTION RISK TEST"
    )

    print(
        "=" * 60
    )

    model = load_model()

    df = load_data()

    # Take one real transaction from dataset
    transaction = (
        df.iloc[0]
        .to_dict()
    )

    actual_label = transaction.get(
        "is_fraud",
        "Unknown"
    )

    result = predict_transaction(
        model,
        transaction
    )

    print(
        "\nTransaction:"
    )

    for key, value in transaction.items():

        if key != "is_fraud":

            print(
                f"{key}: {value}"
            )

    print(
        "\nActual dataset label:"
    )

    print(
        actual_label
    )

    print(
        "\n" + "-" * 60
    )

    print(
        "RISK RESULT"
    )

    print(
        "-" * 60
    )

    print(
        f"Fraud Probability: "
        f"{result['fraud_probability']}"
    )

    print(
        f"Risk Score: "
        f"{result['risk_score']}/100"
    )

    print(
        f"Risk Level: "
        f"{result['risk_level']}"
    )

    print(
        f"Recommendation: "
        f"{result['recommendation']}"
    )


if __name__ == "__main__":

    main()