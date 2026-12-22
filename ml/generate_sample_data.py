"""Generate a reproducible sample transaction dataset.

The raw dataset is not committed to the repository, so this script creates a
dataset with the same columns the pipeline expects. Run it before preprocess.py
when data/raw/transactions.csv is missing.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

CURRENT_DIR = Path(__file__).resolve().parent
sys.path.append(str(CURRENT_DIR))

from config import RAW_DATA_PATH


ROWS = 10000
SEED = 42

COUNTRIES = ["India", "India", "India", "USA", "UK", "UAE", "Singapore"]
DEVICES = ["Android", "Android", "iOS", "Web", "Unknown"]
CHANNELS = ["UPI", "UPI", "Card", "NetBanking", "Wallet", "Other"]


def generate(rows=ROWS, seed=SEED):
    rng = np.random.default_rng(seed)

    # Amounts roughly match the original dataset: mean ~80, range 2-530.
    amount = np.clip(
        rng.lognormal(mean=4.1, sigma=0.55, size=rows),
        2.01,
        530.70,
    ).round(2)

    country = rng.choice(COUNTRIES, size=rows)
    device = rng.choice(DEVICES, size=rows)
    channel = rng.choice(CHANNELS, size=rows)
    num_items = rng.integers(1, 6, size=rows)
    coupon_applied = (rng.random(rows) < 0.18).astype(int)

    # Spread timestamps across the last 90 days.
    now = pd.Timestamp("2026-09-01")
    offsets = rng.integers(0, 90 * 24 * 60, size=rows)
    timestamp = now - pd.to_timedelta(offsets, unit="m")
    hour = timestamp.hour.to_numpy()
    dayofweek = timestamp.day_of_week.to_numpy()
    is_night = ((hour < 6) | (hour >= 23)).astype(int)
    is_weekend = (dayofweek >= 5).astype(int)

    # Fraud probability rises with amount, night, weekend, coupon, and
    # unusual device/channel. Tuned to land around a 6-7% fraud rate.
    logit = (
        -4.1
        + 0.55 * is_night
        + 0.35 * is_weekend
        + 0.45 * coupon_applied
        + 0.8 * np.isin(device, ["Unknown"])
        + 0.5 * np.isin(channel, ["Other"])
        + 0.004 * amount
    )
    fraud_probability = 1 / (1 + np.exp(-logit))
    is_fraud = (rng.random(rows) < fraud_probability).astype(int)

    return pd.DataFrame(
        {
            "transaction_id": [f"TXN{100000 + i}" for i in range(rows)],
            "user_id": [f"USR{1000 + int(u)}" for u in rng.integers(0, 2000, size=rows)],
            "timestamp": timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            "amount": amount,
            "country": country,
            "device": device,
            "channel": channel,
            "num_items": num_items,
            "coupon_applied": coupon_applied,
            "is_fraud": is_fraud,
        }
    )


def main():
    df = generate()

    RAW_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(RAW_DATA_PATH, index=False)

    print(f"Sample dataset saved to: {RAW_DATA_PATH}")
    print(f"Rows: {len(df)}")
    print(f"Fraud rate: {df['is_fraud'].mean() * 100:.2f}%")
    print(f"Average amount: {df['amount'].mean():.2f}")


if __name__ == "__main__":
    main()
