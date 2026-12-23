"""Check the saved splits against PROTOCOL.md, section 2. Trains nothing.

Usage:  python scripts/check_splits.py
Output: results/split_check.json

For the test set, only its size and number of positives are examined.
"""
import json

import pandas as pd

from common import (DATA_FILE, DEVELOPMENT_FILE, FEATURES, RESULTS_DIR, RUN_SEEDS, SETS,
                    TARGET, TEST_ROWS_FILE, check_data_file, load_development)

EXPECTED_SHARE = {"train": 0.60, "validation": 0.10, "calibration": 0.10, "test": 0.20}


def require(condition, message):
    if not condition:
        raise SystemExit(f"FAILED: {message}")


def describe(outcome):
    return {
        "rows": len(outcome),
        "positives": int(outcome.sum()),
        "positive_rate": round(float(outcome.mean()), 6),
    }


def main():
    check_data_file()
    outcome = pd.read_csv(DATA_FILE, usecols=[TARGET])[TARGET]
    test_rows = pd.read_csv(TEST_ROWS_FILE)["row"]
    sets = pd.read_csv(DEVELOPMENT_FILE, index_col="row")

    # Every row is used exactly once: in the test set or in the development sets.
    require(test_rows.is_unique and sets.index.is_unique, "a row is listed twice")
    require(not set(test_rows) & set(sets.index), "a test row is also a development row")
    require(set(test_rows) | set(sets.index) == set(outcome.index), "a row is missing")

    report = {"all_rows": describe(outcome), "test": describe(outcome.loc[test_rows]), "seeds": {}}
    groups = {"test": report["test"]}
    for seed in RUN_SEEDS:
        column = sets[f"seed_{seed}"]
        # Each row has one label per seed, so the three sets cannot overlap.
        require(column.isin(SETS).all(), f"seed {seed} has an unknown or missing label")

        # Read the sets the way later scripts will, and compare with the full file.
        loaded = load_development(seed)
        summary = {}
        for name in SETS:
            X, y = loaded[name]
            require(list(X.columns) == FEATURES, "the inputs are not the 16 in the protocol")
            require(not set(X.index) & set(test_rows), "the loader returned a test row")
            require(X.index.equals(column.index[column == name]), "wrong rows were loaded")
            require((y == outcome.loc[y.index]).all(), "outcomes do not match the dataset")
            summary[name] = describe(y)
            groups[f"{name}, seed {seed}"] = summary[name]
        report["seeds"][str(seed)] = summary

    for label, group in groups.items():
        expected_rows = EXPECTED_SHARE[label.split(",")[0]] * len(outcome)
        require(abs(group["rows"] - expected_rows) <= 1, f"{label} has the wrong size")
        # Stratified sets can differ from the exact share by about one person.
        expected_positives = outcome.mean() * group["rows"]
        require(abs(group["positives"] - expected_positives) <= 2, f"{label} is not stratified")

    # Different seeds must give different training sets.
    columns = [tuple(sets[c]) for c in sets.columns]
    require(len(set(columns)) == len(RUN_SEEDS), "two seeds gave the same split")

    RESULTS_DIR.mkdir(exist_ok=True)
    (RESULTS_DIR / "split_check.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"{'set':<24}{'rows':>9}{'positives':>11}{'rate':>9}")
    for label, group in groups.items():
        print(f"{label:<24}{group['rows']:>9,}{group['positives']:>11,}{group['positive_rate']:>9.4%}")
    print("All checks passed")


if __name__ == "__main__":
    main()
