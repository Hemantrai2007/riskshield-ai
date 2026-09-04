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
    PROCESSED_DATA_PATH,
    REPORT_DIR
)


# ============================================================
# LOAD MODEL
# ============================================================

def load_model():

    if not MODEL_PATH.exists():

        raise FileNotFoundError(
            f"""
Trained model not found.

Expected location:
{MODEL_PATH}

Run:

python ml\\train.py
"""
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
            f"""
Processed dataset not found.

Expected location:
{PROCESSED_DATA_PATH}

Run:

python ml\\preprocess.py
"""
        )

    return pd.read_csv(
        PROCESSED_DATA_PATH
    )


# ============================================================
# RISK LEVEL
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
# RECOMMENDATION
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
# EXPLANATION ENGINE
# ============================================================

def generate_reasons(
    transaction,
    risk_score
):

    reasons = []

    # --------------------------------------------------------
    # HIGH TRANSACTION AMOUNT
    # --------------------------------------------------------

    if "amount" in transaction:

        amount = transaction["amount"]

        try:

            amount = float(amount)

            if amount >= 5000:

                reasons.append(
                    "High transaction amount"
                )

        except:

            pass

    # --------------------------------------------------------
    # NIGHT TRANSACTION
    # --------------------------------------------------------

    if "is_night" in transaction:

        if transaction["is_night"] == 1:

            reasons.append(
                "Transaction occurred during night hours"
            )

    elif "hour" in transaction:

        try:

            hour = int(
                transaction["hour"]
            )

            if hour < 6 or hour >= 23:

                reasons.append(
                    "Transaction occurred during unusual hours"
                )

        except:

            pass

    # --------------------------------------------------------
    # WEEKEND
    # --------------------------------------------------------

    if "is_weekend" in transaction:

        if transaction["is_weekend"] == 1:

            reasons.append(
                "Transaction occurred on weekend"
            )

    # --------------------------------------------------------
    # COUPON
    # --------------------------------------------------------

    if "coupon_applied" in transaction:

        if transaction["coupon_applied"] == 1:

            reasons.append(
                "Coupon was applied"
            )

    # --------------------------------------------------------
    # DEVICE
    # --------------------------------------------------------

    if "device" in transaction:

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
    # CHANNEL
    # --------------------------------------------------------

    if "channel" in transaction:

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
    # RISK SCORE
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
    # FALLBACK
    # --------------------------------------------------------

    if not reasons:

        reasons.append(
            "No major risk indicators detected"
        )

    return reasons


# ============================================================
# ANALYZE ONE TRANSACTION
# ============================================================

def analyze_transaction(
    model,
    transaction
):

    transaction_df = pd.DataFrame(
        [transaction]
    )

    # --------------------------------------------------------
    # Remove target / identifier columns
    # --------------------------------------------------------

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

    features = transaction_df.drop(
        columns=columns_to_remove
    )

    # --------------------------------------------------------
    # ML PREDICTION
    # --------------------------------------------------------

    probability = (
        model.predict_proba(
            features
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

    reasons = generate_reasons(
        transaction,
        risk_score
    )

    return {
        "fraud_probability": round(
            probability,
            4
        ),
        "risk_score": risk_score,
        "risk_level": risk_level,
        "recommendation": recommendation,
        "risk_reasons": " | ".join(
            reasons
        )
    }


# ============================================================
# BATCH ANALYSIS
# ============================================================

def analyze_dataset():

    print(
        "\n" + "=" * 60
    )

    print(
        "RISKSHIELD AI - BATCH RISK ANALYSIS"
    )

    print(
        "=" * 60
    )

    # --------------------------------------------------------
    # LOAD MODEL
    # --------------------------------------------------------

    model = load_model()

    # --------------------------------------------------------
    # LOAD DATA
    # --------------------------------------------------------

    df = load_data()

    print(
        f"\nTransactions loaded: {len(df)}"
    )

    # --------------------------------------------------------
    # ANALYZE TRANSACTIONS
    # --------------------------------------------------------

    results = []

    print(
        "\nAnalyzing transactions..."
    )

    for index, row in df.iterrows():

        transaction = row.to_dict()

        result = analyze_transaction(
            model,
            transaction
        )

        results.append(
            result
        )

        if (index + 1) % 1000 == 0:

            print(
                f"Processed {index + 1} transactions..."
            )

    # --------------------------------------------------------
    # CREATE RESULT DATAFRAME
    # --------------------------------------------------------

    result_df = pd.DataFrame(
        results
    )

    # --------------------------------------------------------
    # COMBINE ORIGINAL DATA + RISK RESULTS
    # --------------------------------------------------------

    final_df = pd.concat(
        [
            df.reset_index(drop=True),
            result_df.reset_index(drop=True)
        ],
        axis=1
    )

    # --------------------------------------------------------
    # SAVE REPORT
    # --------------------------------------------------------

    output_path = (
        REPORT_DIR /
        "risk_analysis.csv"
    )

    final_df.to_csv(
        output_path,
        index=False
    )

    # --------------------------------------------------------
    # DISPLAY SUMMARY
    # --------------------------------------------------------

    print(
        "\n" + "=" * 60
    )

    print(
        "RISK ANALYSIS COMPLETE"
    )

    print(
        "=" * 60
    )

    print(
        f"\nTotal transactions: "
        f"{len(final_df)}"
    )

    print(
        "\nRisk distribution:"
    )

    print(
        final_df[
            "risk_level"
        ].value_counts()
    )

    print(
        "\nRecommendations:"
    )

    print(
        final_df[
            "recommendation"
        ].value_counts()
    )

    print(
        "\nAverage risk score:"
    )

    print(
        round(
            final_df[
                "risk_score"
            ].mean(),
            2
        )
    )

    print(
        "\nHighest risk transactions:"
    )

    high_risk = (
        final_df
        .sort_values(
            "risk_score",
            ascending=False
        )
        .head(10)
    )

    columns_to_display = []

    for column in [
        "transaction_id",
        "amount",
        "risk_score",
        "risk_level",
        "recommendation",
        "risk_reasons"
    ]:

        if column in high_risk.columns:

            columns_to_display.append(
                column
            )

    print(
        high_risk[
            columns_to_display
        ].to_string(
            index=False
        )
    )

    print(
        "\nRisk analysis saved to:"
    )

    print(
        output_path
    )

    return final_df


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    analyze_dataset()