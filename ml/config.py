from pathlib import Path


# ============================================================
# PROJECT ROOT
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent


# ============================================================
# DATA DIRECTORIES
# ============================================================

DATA_DIR = PROJECT_ROOT / "data"

RAW_DATA_DIR = DATA_DIR / "raw"

PROCESSED_DATA_DIR = DATA_DIR / "processed"


# ============================================================
# MODEL AND REPORT DIRECTORIES
# ============================================================

MODEL_DIR = PROJECT_ROOT / "ml" / "models"

REPORT_DIR = PROJECT_ROOT / "reports"


def resolve_csv_path(path: Path, filename_hint: str = "transactions.csv") -> Path:
    """Return the actual CSV file when the dataset is stored in a folder with the same name."""
    if path.exists() and path.is_file():
        return path

    if path.exists() and path.is_dir():
        matches = sorted(path.rglob("*.csv"))
        for candidate in matches:
            if candidate.name.lower() == filename_hint.lower():
                return candidate
        if matches:
            return matches[0]

    if path.parent.exists():
        matches = sorted(path.parent.rglob("*.csv"))
        for candidate in matches:
            if candidate.name.lower() == filename_hint.lower():
                return candidate
        if matches:
            return matches[0]

    return path


# ============================================================
# DATA FILES
# ============================================================

RAW_DATA_PATH = resolve_csv_path(
    RAW_DATA_DIR / "transactions.csv",
    "transactions.csv"
)

PROCESSED_DATA_PATH = (
    PROCESSED_DATA_DIR / "riskshield_transactions.csv"
)


# ============================================================
# TRAINED MODEL
# ============================================================

MODEL_PATH = (
    MODEL_DIR / "riskshield_model.joblib"
)


# ============================================================
# CREATE DIRECTORIES
# ============================================================

RAW_DATA_DIR.mkdir(
    parents=True,
    exist_ok=True
)

PROCESSED_DATA_DIR.mkdir(
    parents=True,
    exist_ok=True
)

MODEL_DIR.mkdir(
    parents=True,
    exist_ok=True
)

REPORT_DIR.mkdir(
    parents=True,
    exist_ok=True
)