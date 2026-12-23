# OpenPulse checklist

Use this to follow the work from start to finish. `PROTOCOL.md` holds the full rules. If the two ever disagree, the protocol wins.

**Now at:** Stage 4, waiting for the author's go-ahead to train.

## How to use it

- A box is ticked only when the work is done and its check has passed.
- **You check** items are for the author. Claude does not tick them.
- **STOP** means work pauses until the author says to continue.
- File names for later stages are planned and may change.

## Rules that apply at every stage

- The test set is not used before Stage 8.
- Nothing is committed or pushed unless the author asks.
- The dataset is never committed.
- Every reported number comes from a file in `results/`.
- A change to the plan is approved first, then logged in `PROTOCOL.md`.
- Results that go against the hypotheses are reported.
- AI help is recorded in `AI_ASSISTANCE.md`.

## Stage 1. Setup, data and protocol

- [x] Set up the repository
- [x] Confirm the dataset checksum
- [x] Rerun the inspection and match the saved results
- [x] Settle the dataset year (Kaggle 2015 file) and the duplicates (keep all rows)
- [x] Approve the protocol (2026-12-22) and its amendments (2026-12-23)
- [x] Commit the protocol amendments
- [x] **You check:** read `scripts/inspect_data.py` and the amended protocol, then update the "Pending" entries in `AI_ASSISTANCE.md`

## Stage 2. Python environment

- [x] Create an environment for this project only
- [x] Fix the version of every package in `requirements.txt`
- [x] Rerun the inspection inside it and get the same results
- [ ] **You check:** you can activate the environment and run the inspection yourself

## Stage 3. Data splits

Files: `scripts/make_splits.py`, `scripts/check_splits.py` and `scripts/common.py`. Results: `results/split_check.json`

- [x] Draw the 20% test set once with seed 42 and save its row numbers
- [x] Split the rest into train, validation and calibration for seeds 42 to 46
- [x] Confirm that no row is in two sets and every row is used
- [x] Confirm that each set has a positive rate of about 9.42%
- [x] Make the development code unable to load the test rows by default
- [x] **You check:** set sizes are about 152,208 train, 25,368 validation, 25,368 calibration and 50,736 test
- [x] **STOP:** author reviews the splits (approved 2026-12-23 22:48 WAT)

## Stage 4. Models

Planned file: `scripts/train_models.py`

- [ ] Prepare three training versions: SMOTE, none and SMOTENC
- [ ] Confirm that resampling and scaling use training data only
- [ ] Confirm that SMOTENC creates no fractional answers
- [ ] Train logistic regression, random forest and XGBoost on each version for all five seeds
- [ ] Confirm that logistic regression converged every time
- [ ] Build the ensemble as a 50/50 average of XGBoost and logistic regression
- [ ] Save validation results
- [ ] **You check:** you can explain what SMOTE and SMOTENC do and why only training data are resampled

## Stage 5. Calibration and threshold

- [ ] Fit Platt scaling and isotonic regression on the calibration set only
- [ ] Choose the main calibrator by mean validation Brier score across the five seeds
- [ ] Set each threshold as the highest value with at least 80% validation recall
- [ ] Record precision and the share of people flagged beside every threshold
- [ ] Draw reliability curves on validation data
- [ ] **You check:** you can explain why 0.5 is not kept as the default cutoff
- [ ] **STOP:** author reviews the validation results

## Stage 6. Uncertainty, routing and tiers

- [ ] Compute entropy, disagreement, combined, distance and random scores
- [ ] Route 5%, 10%, 20% and 30%, and confirm that every score routes the same number of people
- [ ] Apply the original tier rules unchanged, and break results down by risk band
- [ ] Measure false reassurance
- [ ] Run the three checks on whether disagreement is an artefact of SMOTE
- [ ] **You check:** work out entropy and disagreement by hand for one person and match the code

## Stage 7. Full rehearsal on validation data

- [ ] Write the bootstrap intervals (2,000 resamples) and the Holm correction
- [ ] Write the results by sex and age group
- [ ] Write sensitivity checks 1 to 4
- [ ] Decide whether another survey year can be used, and log the decision
- [ ] Run everything from start to finish with validation data standing in for the test set
- [ ] Review the code for errors, including any leak between sets
- [ ] **You check:** go through the code and ask about any line you could not defend
- [ ] Commit the final code
- [ ] **STOP:** author gives written approval to use the test set

## Stage 8. The one test run

This happens once. No setting changes after it.

- [ ] Confirm that the code is committed and nothing has changed since
- [ ] Run the final script on the test set
- [ ] Save all outputs in `results/`
- [ ] If a bug forces a second run, keep both sets of results and log the reason
- [ ] **You check:** the commit used for the run is recorded with the results

## Stage 9. Results

- [ ] Answer H1, H2 and H3 plainly, including any that fail
- [ ] Report missed cases beside the main results
- [ ] Report the results without SMOTE in the main text
- [ ] Make the tables and figures from saved files only
- [ ] **You check:** trace several numbers in each table back to a file in `results/`

## Stage 10. Paper

- [ ] Choose a workshop and check its page limit, deadline and AI policy
- [ ] Find and read the related work, and confirm that every citation exists
- [ ] Draft the paper in the author's writing style
- [ ] Describe the outcome as existing self-reported disease and not future risk
- [ ] Say that no new laboratory tests are needed
- [ ] Include every limitation in section 10 of the protocol
- [ ] Include the project history statement and tell the editor at submission
- [ ] Write the AI assistance statement and settle authorship credit
- [ ] **You check:** every number, citation and claim before submission

## Questions to ask at any stage

1. Which data did this step use, and was the test set involved?
2. Which protocol section does this follow?
3. Which file holds this number?
4. What would the result look like if the hypothesis were wrong?
5. Did anything change from the plan, and is it logged?
