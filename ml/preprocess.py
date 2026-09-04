import sys
from pathlib import Path

import pandas as pd
import numpy as np

CURRENT_DIR = Path(__file__).resolve().parent
sys.path.append(str(CURRENT_DIR))

from config import RAW_DATA_PATH, PROCESSED_DATA_PATH


def load_raw_data():
    """
    Load the original CSV file.
    """

    if not RAW_DATA_PATH.exists():
        raise FileNotFoundError(
            f"Raw dataset not found: {RAW_DATA_PATH}. "
            "Please ensure the CSV file exists in data/raw/."
        )

    if RAW_DATA_PATH.is_dir():
        raise IsADirectoryError(
            f"Expected a CSV file but found a directory: {RAW_DATA_PATH}. "
            "This usually means the dataset is nested inside a folder with the same name."
        )

    try:
        return pd.read_csv(RAW_DATA_PATH)
    except PermissionError as exc:
        raise PermissionError(
            f"Permission denied while reading: {RAW_DATA_PATH}. "
            "This usually means the dataset path is a folder, not a file."
        ) from exc


def clean_column_names(df):
    """
    Standardize column names.
    """

    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    return df


def remove_duplicates(df):
    """
    Remove duplicate transactions.
    """

    before = len(df)

    df = df.drop_duplicates()

    after = len(df)

    print(f"Removed duplicates: {before - after}")

    return df


def convert_timestamp(df):
    """
    Convert timestamp into datetime.
    """

    if "timestamp" in df.columns:

        df["timestamp"] = pd.to_datetime(
            df["timestamp"],
            errors="coerce"
        )

        # Extract useful time features
        df["transaction_hour"] = df["timestamp"].dt.hour

        df["transaction_day"] = df["timestamp"].dt.day

        df["transaction_month"] = df["timestamp"].dt.month

        df["transaction_dayofweek"] = (
            df["timestamp"].dt.dayofweek
        )

        # Weekend indicator
        df["is_weekend"] = (
            df["transaction_dayofweek"] >= 5
        ).astype(int)

        # Night transaction indicator
        df["is_night"] = (
            (df["transaction_hour"] < 6)
            | (df["transaction_hour"] >= 23)
        ).astype(int)

    return df


def clean_numeric_columns(df):
    """
    Clean important numeric columns.
    """

    numeric_columns = [
        "amount",
        "num_items"
    ]

    for column in numeric_columns:

        if column in df.columns:

            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

            df[column] = df[column].fillna(
                df[column].median()
            )

    return df


def clean_categorical_columns(df):
    """
    Fill missing categorical values.
    """

    categorical_columns = [
        "country",
        "device",
        "channel"
    ]

    for column in categorical_columns:

        if column in df.columns:

            df[column] = (
                df[column]
                .astype(str)
                .replace("nan", "Unknown")
                .fillna("Unknown")
            )

    return df


def validate_target(df):
    """
    Validate the fraud target column.
    """

    if "is_fraud" not in df.columns:
        raise ValueError(
            "Target column 'is_fraud' was not found."
        )

    df["is_fraud"] = pd.to_numeric(
        df["is_fraud"],
        errors="coerce"
    )

    df = df.dropna(subset=["is_fraud"])

    df["is_fraud"] = df["is_fraud"].astype(int)

    return df


def preprocess_data(df):
    """
    Run the complete preprocessing pipeline.
    """

    print("\nStarting preprocessing...")

    df = clean_column_names(df)

    df = remove_duplicates(df)

    df = convert_timestamp(df)

    df = clean_numeric_columns(df)

    df = clean_categorical_columns(df)

    df = validate_target(df)

    return df


def save_processed_data(df):
    """
    Save cleaned dataset.
    """

    df.to_csv(
        PROCESSED_DATA_PATH,
        index=False
    )

    print(
        f"\nProcessed dataset saved to:\n"
        f"{PROCESSED_DATA_PATH}"
    )


def main():

    df = load_raw_data()

    print(f"Original dataset shape: {df.shape}")

    df = preprocess_data(df)

    print(f"Processed dataset shape: {df.shape}")

    print("\nFinal columns:")

    for column in df.columns:
        print(f" - {column}")

    print("\nMissing values after preprocessing:")

    print(df.isnull().sum())

    save_processed_data(df)


if __name__ == "__main__":
    main()