import sys
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

CURRENT_DIR = Path(__file__).resolve().parent
sys.path.append(str(CURRENT_DIR))

from config import PROCESSED_DATA_PATH, PROJECT_ROOT


REPORT_DIR = PROJECT_ROOT / "reports"

REPORT_DIR.mkdir(
    parents=True,
    exist_ok=True
)


def load_processed_data():

    if not PROCESSED_DATA_PATH.exists():

        raise FileNotFoundError(
            "Processed dataset not found. "
            "Run preprocess.py first."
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


def fraud_distribution(df):

    plt.figure(figsize=(7, 5))

    sns.countplot(
        data=df,
        x="is_fraud"
    )

    plt.title(
        "Fraud vs Legitimate Transactions"
    )

    plt.xlabel(
        "Transaction Type"
    )

    plt.ylabel(
        "Number of Transactions"
    )

    plt.tight_layout()

    plt.savefig(
        REPORT_DIR / "fraud_distribution.png"
    )

    plt.close()


def amount_distribution(df):

    plt.figure(figsize=(8, 5))

    sns.histplot(
        data=df,
        x="amount",
        hue="is_fraud",
        bins=50,
        kde=True
    )

    plt.title(
        "Transaction Amount Distribution"
    )

    plt.xlabel(
        "Transaction Amount"
    )

    plt.ylabel(
        "Frequency"
    )

    plt.tight_layout()

    plt.savefig(
        REPORT_DIR / "amount_distribution.png"
    )

    plt.close()


def fraud_by_device(df):

    if "device" not in df.columns:
        return

    fraud_rate = (
        df.groupby("device")["is_fraud"]
        .mean()
        .sort_values(ascending=False)
    )

    plt.figure(figsize=(8, 5))

    fraud_rate.plot(
        kind="bar"
    )

    plt.title(
        "Fraud Rate by Device"
    )

    plt.xlabel(
        "Device"
    )

    plt.ylabel(
        "Fraud Rate"
    )

    plt.tight_layout()

    plt.savefig(
        REPORT_DIR / "fraud_by_device.png"
    )

    plt.close()


def fraud_by_channel(df):

    if "channel" not in df.columns:
        return

    fraud_rate = (
        df.groupby("channel")["is_fraud"]
        .mean()
        .sort_values(ascending=False)
    )

    plt.figure(figsize=(8, 5))

    fraud_rate.plot(
        kind="bar"
    )

    plt.title(
        "Fraud Rate by Channel"
    )

    plt.xlabel(
        "Channel"
    )

    plt.ylabel(
        "Fraud Rate"
    )

    plt.tight_layout()

    plt.savefig(
        REPORT_DIR / "fraud_by_channel.png"
    )

    plt.close()


def generate_summary(df):

    total = len(df)

    fraud_count = df["is_fraud"].sum()

    legitimate_count = total - fraud_count

    fraud_rate = (
        fraud_count / total
    ) * 100

    summary = f"""
RISKSHIELD AI
DAY 1 DATA ANALYSIS REPORT
========================================

Total transactions:
{total}

Fraudulent transactions:
{fraud_count}

Legitimate transactions:
{legitimate_count}

Fraud rate:
{fraud_rate:.2f}%

Average transaction amount:
{df["amount"].mean():.2f}

Maximum transaction amount:
{df["amount"].max():.2f}

Minimum transaction amount:
{df["amount"].min():.2f}
"""

    report_path = (
        REPORT_DIR / "day1_summary.txt"
    )

    with open(
        report_path,
        "w",
        encoding="utf-8"
    ) as file:

        file.write(summary)

    print(summary)

    print(
        f"\nReport saved to:\n{report_path}"
    )


def main():

    df = load_processed_data()

    fraud_distribution(df)

    amount_distribution(df)

    fraud_by_device(df)

    fraud_by_channel(df)

    generate_summary(df)

    print(
        "\nEDA completed successfully."
    )


if __name__ == "__main__":
    main()