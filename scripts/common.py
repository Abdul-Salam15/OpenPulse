"""Settings and data loading shared by the experiment scripts.

This file has no function that loads the test set. Development code therefore
cannot read a test row by accident (PROTOCOL.md, section 9).
"""
import hashlib
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "brfss2015.csv"
SPLITS_DIR = ROOT / "splits"
RESULTS_DIR = ROOT / "results"
TEST_ROWS_FILE = SPLITS_DIR / "test_rows.csv"
DEVELOPMENT_FILE = SPLITS_DIR / "development_sets.csv"

# The file described in data/README.md.
DATA_SHA256 = "953fb23bb131736d7879539a071d3f6d1eaae8d4867ab05335d0ba89b94d5f99"

TARGET = "HeartDiseaseorAttack"
FEATURES = [
    "HighBP", "HighChol", "BMI", "Smoker", "Stroke", "Diabetes",
    "PhysActivity", "Fruits", "Veggies", "HvyAlcoholConsump",
    "GenHlth", "MentHlth", "PhysHlth", "DiffWalk", "Sex", "Age",
]

TEST_SEED = 42
RUN_SEEDS = [42, 43, 44, 45, 46]
SETS = ["train", "validation", "calibration"]


def check_data_file():
    """Stop if the dataset is not the exact file the protocol describes."""
    found = hashlib.sha256(DATA_FILE.read_bytes()).hexdigest()
    if found != DATA_SHA256:
        raise SystemExit(f"{DATA_FILE} is not the expected file. SHA-256: {found}")


def load_development(seed):
    """Return {"train": (X, y), "validation": (X, y), "calibration": (X, y)}.

    Test rows are skipped while the file is being read, so they never reach memory
    as data. The index of X and y is the row number in the CSV, counting from 0.
    """
    if seed not in RUN_SEEDS:
        raise ValueError(f"seed must be one of {RUN_SEEDS}")
    check_data_file()
    test_rows = pd.read_csv(TEST_ROWS_FILE)["row"]
    sets = pd.read_csv(DEVELOPMENT_FILE, index_col="row")

    # Line 0 of the CSV is the header, so data row r is on line r + 1.
    df = pd.read_csv(DATA_FILE, usecols=FEATURES + [TARGET], skiprows=list(test_rows + 1))
    if len(df) != len(sets):
        raise SystemExit("The split files do not match the dataset")
    df.index = sets.index  # both are in file order

    loaded = {}
    for name in SETS:
        part = df[sets[f"seed_{seed}"] == name]
        loaded[name] = (part[FEATURES], part[TARGET].astype(int))
    return loaded
