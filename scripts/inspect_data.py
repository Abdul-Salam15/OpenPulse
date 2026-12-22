"""Record basic facts about the dataset. Trains nothing and makes no split.

Usage:  python scripts/inspect_data.py data/brfss2022.csv
Output: results/data_inspection.json

It answers two questions from the project brief:
  1. Which survey year does the file match?  (fingerprint: checksum, size, columns)
  2. What did drop_duplicates() do in the original system?
"""
import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

TARGET = "HeartDiseaseorAttack"

# The 16 inputs used by the original system (CardioXAI, ml_pipeline/prepare_data.py).
FEATURES = [
    "HighBP", "HighChol", "BMI", "Smoker", "Stroke", "Diabetes",
    "PhysActivity", "Fruits", "Veggies", "HvyAlcoholConsump",
    "GenHlth", "MentHlth", "PhysHlth", "DiffWalk", "Sex", "Age",
]


def sha256(path):
    """Checksum of the raw bytes, so anyone can confirm they hold the same file."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def outcome_summary(df):
    return {
        "rows": len(df),
        "positives": int(df[TARGET].sum()),
        "positive_rate": round(float(df[TARGET].mean()), 6),
    }


def duplicate_summary(df):
    """Describe what removing repeated rows does to df, given its columns."""
    # keep="first" retains one copy of each distinct row, as the original code did.
    is_repeat = df.duplicated(keep="first")
    repeats = df[is_repeat]
    return {
        "columns_compared": df.shape[1],
        "all_rows": outcome_summary(df),
        "after_drop_duplicates": outcome_summary(df[~is_repeat]),
        "removed_rows": outcome_summary(repeats),
        "share_of_negatives_removed": round(
            float((repeats[TARGET] == 0).sum() / (df[TARGET] == 0).sum()), 6),
        "share_of_positives_removed": round(
            float((repeats[TARGET] == 1).sum() / (df[TARGET] == 1).sum()), 6),
    }


def conflicting_patterns(df):
    """Count rows whose exact answers occur with both outcomes.

    No model using these inputs can get all of these rows right.
    """
    rate = df.groupby(FEATURES)[TARGET].transform("mean")
    mixed = (rate > 0) & (rate < 1)
    return {
        "distinct_input_patterns": int(df[FEATURES].drop_duplicates().shape[0]),
        "rows_in_patterns_with_both_outcomes": int(mixed.sum()),
        "positives_in_those_rows": int(df.loc[mixed, TARGET].sum()),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--out", type=Path, default=Path("results/data_inspection.json"))
    args = parser.parse_args()

    df = pd.read_csv(args.csv)
    missing = [c for c in FEATURES + [TARGET] if c not in df.columns]
    if missing:
        raise SystemExit(f"Expected columns are missing: {missing}")
    if not df[TARGET].isin([0, 1]).all():
        raise SystemExit(f"{TARGET} must contain only 0 and 1")

    used = df[FEATURES + [TARGET]]
    report = {
        "file": {
            "name": args.csv.name,
            "bytes": args.csv.stat().st_size,
            "sha256": sha256(args.csv),
        },
        "columns": list(df.columns),
        "missing_values": int(df.isna().sum().sum()),
        "value_ranges": {c: [float(df[c].min()), float(df[c].max())] for c in df.columns},
        "outcome": outcome_summary(df),
        "duplicates_all_columns": duplicate_summary(df),
        # The original code selected its 17 columns first and dropped duplicates second.
        "duplicates_original_columns": duplicate_summary(used),
        "conflicting_patterns_original_inputs": conflicting_patterns(used),
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
