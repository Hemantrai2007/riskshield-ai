import sys
from pathlib import Path

import joblib
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


# ============================================================
# IMPORT PROJECT CONFIGURATION
# ============================================================

CURRENT_DIR = Path(__file__).resolve().parent

sys.path.append(str(CURRENT_DIR))

from config import (
    PROCESSED_DATA_PATH,
    MODEL_PATH,
    REPORT_DIR
)


# ============================================================
# LOAD PROCESSED DATA
# ============================================================

def load_data():

    if not PROCESSED_DATA_PATH.exists():

        raise FileNotFoundError(
            f"\nProcessed dataset not found:\n"
            f"{PROCESSED_DATA_PATH}\n\n"
            f"Run this command first:\n"
            f"python ml\\preprocess.py"
        )

    if PROCESSED_DATA_PATH.is_dir():
        raise IsADirectoryError(
            f"Expected a CSV file but found a directory: {PROCESSED_DATA_PATH}. "
            "Check that the processed dataset path is a file, not a folder."
        )

    try:
        df = pd.read_csv(
            PROCESSED_DATA_PATH
        )
    except PermissionError as exc:
        raise PermissionError(
            f"Permission denied while reading: {PROCESSED_DATA_PATH}. "
            "The path may be a directory instead of a file."
        ) from exc

    print("\nDataset loaded successfully.")

    print(
        f"Rows: {df.shape[0]}"
    )

    print(
        f"Columns: {df.shape[1]}"
    )

    return df


# ============================================================
# PREPARE FEATURES
# ============================================================

def prepare_features(df):

    target = "is_fraud"

    # Check target
    if target not in df.columns:

        raise ValueError(
            "\nThe column 'is_fraud' was not found.\n"
            "Available columns are:\n"
            + "\n".join(df.columns)
        )

    # Columns that identify a transaction/user.
    # These should not be used as model features.
    columns_to_remove = [
        "is_fraud",
        "transaction_id",
        "user_id",
        "timestamp"
    ]

    # Only remove columns that actually exist.
    columns_to_remove = [
        column
        for column in columns_to_remove
        if column in df.columns
    ]

    X = df.drop(
        columns=columns_to_remove
    )

    y = df[target]

    return X, y


# ============================================================
# IDENTIFY NUMERICAL AND CATEGORICAL FEATURES
# ============================================================

def identify_columns(X):

    numerical_columns = (
        X.select_dtypes(
            include=[
                "int64",
                "float64",
                "int32",
                "float32"
            ]
        )
        .columns
        .tolist()
    )

    categorical_columns = (
        X.select_dtypes(
            include=[
                "object",
                "category",
                "bool"
            ]
        )
        .columns
        .tolist()
    )

    return (
        numerical_columns,
        categorical_columns
    )


# ============================================================
# CREATE PREPROCESSOR
# ============================================================

def create_preprocessor(
    numerical_columns,
    categorical_columns
):

    transformers = []

    # Numerical preprocessing
    if numerical_columns:

        numerical_pipeline = Pipeline(
            steps=[
                (
                    "imputer",
                    SimpleImputer(
                        strategy="median"
                    )
                )
            ]
        )

        transformers.append(
            (
                "numeric",
                numerical_pipeline,
                numerical_columns
            )
        )

    # Categorical preprocessing
    if categorical_columns:

        categorical_pipeline = Pipeline(
            steps=[
                (
                    "imputer",
                    SimpleImputer(
                        strategy="most_frequent"
                    )
                ),
                (
                    "encoder",
                    OneHotEncoder(
                        handle_unknown="ignore"
                    )
                )
            ]
        )

        transformers.append(
            (
                "categorical",
                categorical_pipeline,
                categorical_columns
            )
        )

    preprocessor = ColumnTransformer(
        transformers=transformers
    )

    return preprocessor


# ============================================================
# CREATE RANDOM FOREST
# ============================================================

def create_model():

    model = RandomForestClassifier(
        n_estimators=200,
        random_state=42,
        class_weight="balanced",
        n_jobs=-1
    )

    return model


# ============================================================
# TRAIN MODEL
# ============================================================

def train_model():

    print("\n" + "=" * 60)

    print(
        "RISKSHIELD AI - MODEL TRAINING"
    )

    print("=" * 60)

    # --------------------------------------------------------
    # LOAD DATA
    # --------------------------------------------------------

    df = load_data()

    # --------------------------------------------------------
    # PREPARE FEATURES
    # --------------------------------------------------------

    X, y = prepare_features(
        df
    )

    print(
        f"\nNumber of features: {X.shape[1]}"
    )

    print(
        f"Number of transactions: {X.shape[0]}"
    )

    # --------------------------------------------------------
    # DISPLAY TARGET DISTRIBUTION
    # --------------------------------------------------------

    print(
        "\nTarget distribution:"
    )

    print(
        y.value_counts()
    )

    # --------------------------------------------------------
    # IDENTIFY FEATURE TYPES
    # --------------------------------------------------------

    (
        numerical_columns,
        categorical_columns
    ) = identify_columns(X)

    print(
        "\nNumerical features:"
    )

    for column in numerical_columns:

        print(
            f" - {column}"
        )

    print(
        "\nCategorical features:"
    )

    for column in categorical_columns:

        print(
            f" - {column}"
        )

    # --------------------------------------------------------
    # TRAIN / TEST SPLIT
    # --------------------------------------------------------

    X_train, X_test, y_train, y_test = (
        train_test_split(
            X,
            y,
            test_size=0.20,
            random_state=42,
            stratify=y
        )
    )

    print(
        f"\nTraining records: {len(X_train)}"
    )

    print(
        f"Testing records: {len(X_test)}"
    )

    # --------------------------------------------------------
    # PREPROCESSOR
    # --------------------------------------------------------

    preprocessor = create_preprocessor(
        numerical_columns,
        categorical_columns
    )

    # --------------------------------------------------------
    # MODEL
    # --------------------------------------------------------

    model = create_model()

    # --------------------------------------------------------
    # COMPLETE PIPELINE
    # --------------------------------------------------------

    pipeline = Pipeline(
        steps=[
            (
                "preprocessor",
                preprocessor
            ),
            (
                "classifier",
                model
            )
        ]
    )

    # --------------------------------------------------------
    # TRAIN
    # --------------------------------------------------------

    print(
        "\nTraining Random Forest..."
    )

    pipeline.fit(
        X_train,
        y_train
    )

    print(
        "Training completed successfully."
    )

    # --------------------------------------------------------
    # PREDICTIONS
    # --------------------------------------------------------

    y_pred = pipeline.predict(
        X_test
    )

    y_probability = pipeline.predict_proba(
        X_test
    )[:, 1]

    # --------------------------------------------------------
    # METRICS
    # --------------------------------------------------------

    accuracy = accuracy_score(
        y_test,
        y_pred
    )

    precision = precision_score(
        y_test,
        y_pred,
        zero_division=0
    )

    recall = recall_score(
        y_test,
        y_pred,
        zero_division=0
    )

    f1 = f1_score(
        y_test,
        y_pred,
        zero_division=0
    )

    confusion = confusion_matrix(
        y_test,
        y_pred
    )

    # --------------------------------------------------------
    # DISPLAY RESULTS
    # --------------------------------------------------------

    print(
        "\n" + "=" * 60
    )

    print(
        "MODEL PERFORMANCE"
    )

    print(
        "=" * 60
    )

    print(
        f"\nAccuracy : {accuracy:.4f}"
    )

    print(
        f"Precision: {precision:.4f}"
    )

    print(
        f"Recall   : {recall:.4f}"
    )

    print(
        f"F1 Score : {f1:.4f}"
    )

    print(
        "\nConfusion Matrix:"
    )

    print(
        confusion
    )

    print(
        "\nClassification Report:"
    )

    print(
        classification_report(
            y_test,
            y_pred,
            zero_division=0
        )
    )

    # --------------------------------------------------------
    # SAVE MODEL
    # --------------------------------------------------------

    joblib.dump(
        pipeline,
        MODEL_PATH
    )

    print(
        "\nModel saved successfully:"
    )

    print(
        MODEL_PATH
    )

    # --------------------------------------------------------
    # SAVE METRICS
    # --------------------------------------------------------

    metrics_path = (
        REPORT_DIR / "model_metrics.txt"
    )

    with open(
        metrics_path,
        "w",
        encoding="utf-8"
    ) as file:

        file.write(
            "RISKSHIELD AI - MODEL EVALUATION\n"
        )

        file.write(
            "=" * 50
            + "\n\n"
        )

        file.write(
            f"Accuracy : {accuracy:.4f}\n"
        )

        file.write(
            f"Precision: {precision:.4f}\n"
        )

        file.write(
            f"Recall   : {recall:.4f}\n"
        )

        file.write(
            f"F1 Score : {f1:.4f}\n\n"
        )

        file.write(
            "Confusion Matrix:\n"
        )

        file.write(
            str(confusion)
        )

    print(
        "\nMetrics saved to:"
    )

    print(
        metrics_path
    )


# ============================================================
# PROGRAM START
# ============================================================

if __name__ == "__main__":

    train_model()