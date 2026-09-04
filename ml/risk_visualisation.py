import sys
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


# ============================================================
# PROJECT PATH
# ============================================================

CURRENT_DIR = Path(__file__).resolve().parent

sys.path.append(
    str(CURRENT_DIR)
)

from config import REPORT_DIR


# ============================================================
# LOAD RISK REPORT
# ============================================================

def load_risk_data():

    file_path = (
        REPORT_DIR /
        "risk_analysis.csv"
    )

    if not file_path.exists():

        raise FileNotFoundError(
            "risk_analysis.csv not found.\n"
            "Run risk_engine.py first."
        )

    return pd.read_csv(
        file_path
    )


# ============================================================
# RISK DISTRIBUTION
# ============================================================

def create_risk_distribution(
    df
):

    counts = (
        df["risk_level"]
        .value_counts()
    )

    plt.figure(
        figsize=(8, 6)
    )

    counts.plot(
        kind="bar"
    )

    plt.title(
        "Risk Level Distribution"
    )

    plt.xlabel(
        "Risk Level"
    )

    plt.ylabel(
        "Number of Transactions"
    )

    plt.xticks(
        rotation=0
    )

    plt.tight_layout()

    output_path = (
        REPORT_DIR /
        "risk_distribution.png"
    )

    plt.savefig(
        output_path,
        dpi=150
    )

    plt.close()

    print(
        f"Saved: {output_path}"
    )


# ============================================================
# RISK SCORE DISTRIBUTION
# ============================================================

def create_score_distribution(
    df
):

    plt.figure(
        figsize=(8, 6)
    )

    plt.hist(
        df["risk_score"],
        bins=20
    )

    plt.title(
        "Transaction Risk Score Distribution"
    )

    plt.xlabel(
        "Risk Score"
    )

    plt.ylabel(
        "Number of Transactions"
    )

    plt.tight_layout()

    output_path = (
        REPORT_DIR /
        "risk_score_distribution.png"
    )

    plt.savefig(
        output_path,
        dpi=150
    )

    plt.close()

    print(
        f"Saved: {output_path}"
    )


# ============================================================
# MAIN
# ============================================================

def main():

    print(
        "\nGenerating risk visualizations..."
    )

    df = load_risk_data()

    create_risk_distribution(
        df
    )

    create_score_distribution(
        df
    )

    print(
        "\nVisualization generation completed."
    )


if __name__ == "__main__":

    main()