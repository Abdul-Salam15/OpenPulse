"""Create the data splits described in PROTOCOL.md, section 2. Trains nothing.

Usage:  python scripts/make_splits.py
Output: splits/test_rows.csv         row numbers of the test set, drawn once
        splits/development_sets.csv  set of every other row, for each run seed

The outcome column is the only column read. It is needed to stratify, which means
giving every set the same share of people who report heart disease.
"""
import pandas as pd
from sklearn.model_selection import train_test_split

from common import (DATA_FILE, DEVELOPMENT_FILE, RUN_SEEDS, SPLITS_DIR, TARGET,
                    TEST_ROWS_FILE, TEST_SEED, check_data_file)

TEST_SHARE = 0.20
VALIDATION_SHARE = 0.10
CALIBRATION_SHARE = 0.10


def split(rows, outcome, size, seed):
    """Divide row numbers into two stratified parts. The second has `size` rows."""
    return train_test_split(
        rows, test_size=size, random_state=seed, stratify=outcome.loc[rows])


def main():
    # The test set is drawn once, so an existing split is never replaced.
    if TEST_ROWS_FILE.exists() or DEVELOPMENT_FILE.exists():
        raise SystemExit("Split files already exist and will not be replaced.")

    check_data_file()
    outcome = pd.read_csv(DATA_FILE, usecols=[TARGET])[TARGET]
    total = len(outcome)
    n_test = round(total * TEST_SHARE)
    n_validation = round(total * VALIDATION_SHARE)
    n_calibration = round(total * CALIBRATION_SHARE)

    development, test = split(outcome.index, outcome, n_test, TEST_SEED)

    # One column per seed. The test set stays the same for all of them.
    sets = pd.DataFrame(index=development.sort_values())
    sets.index.name = "row"
    for seed in RUN_SEEDS:
        # First separate training rows, then halve what is left.
        train, held_out = split(development, outcome, n_validation + n_calibration, seed)
        validation, calibration = split(held_out, outcome, n_calibration, seed)
        column = pd.Series(index=sets.index, dtype="object")
        column.loc[train] = "train"
        column.loc[validation] = "validation"
        column.loc[calibration] = "calibration"
        sets[f"seed_{seed}"] = column

    SPLITS_DIR.mkdir(exist_ok=True)
    pd.DataFrame({"row": test.sort_values()}).to_csv(
        TEST_ROWS_FILE, index=False, lineterminator="\n")
    sets.to_csv(DEVELOPMENT_FILE, lineterminator="\n")
    print(f"Saved {len(test):,} test rows and {len(sets):,} development rows")


if __name__ == "__main__":
    main()
