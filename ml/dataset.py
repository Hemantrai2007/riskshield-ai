import sys
from pathlib import Path

import pandas as pd

# Allow imports from the ml directory
CURRENT_DIR = Path(__file__).resolve().parent
sys.path.append(str(CURRENT_DIR))

from config import RAW_DATA_PATH


def load_dataset():
    """
    Load the raw transaction dataset.
    """
    if not RAW_DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found at: {RAW_DATA_PATH}\n"
            "Please put the CSV file inside data/raw/ or point to the actual dataset file."
        )

    if RAW_DATA_PATH.is_dir():
        raise IsADirectoryError(
            f"Expected a CSV file but found a directory: {RAW_DATA_PATH}. "
            "The dataset may be stored inside a folder named transactions.csv."
        )

    try:
        df = pd.read_csv(RAW_DATA_PATH)
    except PermissionError as exc:
        raise PermissionError(
            f"Permission denied while reading: {RAW_DATA_PATH}. "
            "This usually means the dataset path is a folder, not a file."
        ) from exc

    return df


def inspect_dataset(df):
    """
    Print basic information about the dataset.
    """

    print("\n" + "=" * 60)
    print("RISKSHIELD AI - DATASET INSPECTION")
    print("=" * 60)

    print("\nDataset shape:")
    print(df.shape)

    print("\nColumns:")
    for column in df.columns:
        print(f" - {column}")

    print("\nFirst 5 rows:")
    print(df.head())

    print("\nData types:")
    print(df.dtypes)

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nDuplicate rows:")
    print(df.duplicated().sum())

    print("\nStatistical summary:")
    print(df.describe(include="all").transpose())

    if "is_fraud" in df.columns:
        print("\nFraud distribution:")

        fraud_counts = df["is_fraud"].value_counts()

        print(fraud_counts)

        print("\nFraud percentage:")

        fraud_percentage = df["is_fraud"].value_counts(normalize=True) * 100

        print(fraud_percentage)


def main():
    df = load_dataset()

    inspect_dataset(df)


if __name__ == "__main__":
    main()