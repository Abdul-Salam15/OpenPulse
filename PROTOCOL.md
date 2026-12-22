# OpenPulse analysis protocol

**Status:** APPROVED by Abdul-Salam Adebayo on 2026-12-22, before any model was trained under this protocol.

**Research question:** Can confidence tiers identify the predictions a heart disease screening model is likely to get wrong, and does calibration improve them?

Once approved, any change is recorded in the log at the end with its date and reason. Data figures below come from `results/data_inspection.json` unless another source is named.

## 1. Data

### Survey year

The file is the Kaggle Heart Disease Health Indicators Dataset, derived from the **2015** BRFSS survey. The "BRFSS 2022" label in the original code and documentation is wrong. The evidence is as follows.

1. The published Kaggle file is named `heart_disease_health_indicators_BRFSS2015.csv` and has the row count (253,680) and column names the original project reports.
2. Applying the original column selection and `drop_duplicates()` to it gives exactly 186,487 rows and a 12.2% positive rate, the figures the original project reports.
3. The CSV inside the Kaggle archive is dated 10 March 2022, before data collection for the 2022 survey could have ended.

The year itself rests on the Kaggle author's label. The file has not been rebuilt from the CDC's raw 2015 data. The author's own `brfss2022.csv` was not available for this check, so its checksum should be compared with the one in `data/README.md`.

### Contents

| Item | Value |
|---|---|
| Rows | 253,680 |
| Columns | 22 (outcome plus 21 others) |
| Missing values | 0 |
| Positives | 23,893 (9.42%) |

The outcome, `HeartDiseaseorAttack`, is self-reported existing coronary heart disease or heart attack. It is not future risk.

The inputs are the 16 used by the original system: `HighBP`, `HighChol`, `BMI`, `Smoker`, `Stroke`, `Diabetes`, `PhysActivity`, `Fruits`, `Veggies`, `HvyAlcoholConsump`, `GenHlth`, `MentHlth`, `PhysHlth`, `DiffWalk`, `Sex` and `Age`.

`HighChol` depends on an earlier blood test. The paper will say that no new laboratory tests are needed.

### Duplicates

| Version | Rows | Positives | Positive rate |
|---|---|---|---|
| All rows | 253,680 | 23,893 | 9.42% |
| Exact repeats removed, all 22 columns | 229,781 | 23,717 | 10.32% |
| Repeats removed as in the original system, 17 columns | 186,487 | 22,780 | 12.22% |

The original system dropped five columns before it looked for duplicates. It removed 67,193 rows, although only 23,899 rows are repeats across all 22 columns. At least 43,294 of the removed rows therefore differed from every retained copy on a recorded answer and were not duplicate records in the file.

Removal was also uneven. It took 28.8% of negatives and 4.7% of positives, because healthy people more often give identical answers. This raised the positive rate from 9.42% to 12.22%.

The remaining 23,899 exact repeats cannot be classified as errors or as different people, since the file has no respondent ID. **The main analysis keeps all rows.** Two sensitivity checks cover the alternative (section 8).

## 2. Splits

| Set | Share | Used for |
|---|---|---|
| Train | 60% | Fitting models. SMOTE is applied here only |
| Validation | 10% | Ensemble weights, choice of calibrator, classification threshold |
| Calibration | 10% | Fitting calibrators only |
| Test | 20% | One final evaluation |

All splits are stratified by outcome. The test set is drawn once with seed 42. The other three sets are redrawn from the remaining 80% with seeds 42, 43, 44, 45 and 46, and the models are refitted each time, so variation across seeds covers both the split and the fit.

**Known limitation.** The original system was developed on this same dataset and its test results were seen. The new test set will contain rows that system used. No choice in this protocol is based on those test results, but the test set is not wholly unseen by the project. A different survey year would be a stronger test.

## 3. Models

Logistic regression, random forest and XGBoost use the original hyperparameters with no further tuning. "Original" means what the CardioXAI code does (`ml_pipeline/train_models.py`). That code applies no feature scaling, no outlier capping and no hyperparameter search, so neither does this study.

- Logistic regression: `lbfgs`, `max_iter=1000`
- Random forest: 200 trees, `max_depth=15`, `min_samples_split=5`
- XGBoost: 200 trees, `max_depth=6`, `learning_rate=0.1`

The ensemble averages XGBoost and logistic regression, weighted by validation AUC as in the original. Random forest is reported for comparison only. Every model is fitted with and without SMOTE.

## 4. Calibration

Three versions are compared: none, Platt scaling (logistic regression on the model's log-odds) and isotonic regression. Each is fitted to XGBoost and logistic regression separately on the calibration set, which keeps its natural positive rate. The calibrated probabilities are then averaged with weights set as in section 3. Calibrating the members first gives disagreement a clear meaning, since both probabilities are then on the same scale.

Averaging calibrated models does not guarantee a calibrated ensemble, so the ensemble's own reliability is reported. The main calibrated version is whichever of Platt or isotonic has the lower mean ensemble Brier score on validation across the five seeds. Both are reported.

## 5. Classification threshold

For each seed and each model version, the threshold is the highest value that reaches **at least 80% recall on validation**. The same rule is applied to uncalibrated and calibrated versions so that they are compared at similar recall. The resulting precision and the share of people flagged are always reported beside it.

Two alternatives are secondary: the threshold with the highest validation F1, and the original 0.5 cutoff.

An error is a case where the thresholded prediction differs from the recorded outcome.

## 6. Uncertainty scores and routing

With p the ensemble probability and t the threshold:

| Score | Definition | Most uncertain when |
|---|---|---|
| Entropy | Binary entropy of p, base 2 | High |
| Disagreement | \|p_xgb - p_lr\| | High |
| Combined | Mean of the entropy and disagreement percentile ranks, using validation set distributions | High |
| Distance | \|p - t\| | Low |
| Random | Random order, averaged over 100 draws | n/a |

Each score routes the most uncertain 5%, 10%, 20% and 30% of the test set. Every score routes exactly the same number of people, and ties are broken at random with a fixed seed.

**Interpretation note.** Entropy peaks at p = 0.5, not at the threshold. After calibration most probabilities should lie below 0.5, where entropy simply rises with p. Routing by entropy would then nearly amount to routing the people with the highest predicted risk. The rank correlation between entropy and p is reported to show how far this holds.

### Original tiers

The original rules are evaluated unchanged on the version closest to the original system (SMOTE, no calibration, 0.5 cutoff).

- High: disagreement <= 0.15 and entropy <= 0.85
- Low: disagreement > 0.25 or entropy > 0.95
- Medium: everything else

In terms of the ensemble probability, entropy alone puts anyone between about 0.37 and 0.63 in the low tier and lets nobody between about 0.28 and 0.72 into the high tier.

The original application showed people a risk band and not a yes or no label. The bands were low (below 30%), moderate (30% to 60%) and high (above 60%), and the score was withheld in the low tier. Tier results are therefore also broken down by band. The outcome of most concern is **false reassurance**, meaning a person who reports heart disease, is not in the low tier and is shown a low risk band. Its count and its share of all positives are reported.

Size, error rate and missed cases are reported per tier. Routing the low tier is compared with each score routing the same number of people. The same rules are then applied to the calibrated version to show how the tiers change.

## 7. Hypotheses and measures

The primary measure is the **share of all errors captured when 20% of cases are routed**. The three primary comparisons use the SMOTE-trained ensemble and the 80% recall threshold.

| | Comparison | Hypothesis |
|---|---|---|
| H1 | Combined score vs random, uncalibrated | Combined captures more errors |
| H2 | Combined score, calibrated vs uncalibrated | Calibration increases the share captured |
| H3 | Combined vs entropy alone, calibrated | Disagreement adds information |

Tests are two-sided with Holm correction across the three. A result in the opposite direction, or an interval that includes zero, is reported as plainly as a positive one. Everything else is secondary and labelled as such.

**Secondary measures**

- AUC, average precision, Brier score and reliability curves
- Error rate among those not routed
- Missed heart disease cases among those not routed, as a count and as a share of all positives
- Risk-coverage curves and the area under them
- The primary measure at 5%, 10% and 30%, for every score, with and without SMOTE
- Results by sex and by age group (18 to 44, 45 to 64, 65 and over), including calibration

The study does not measure how accurate a physician would be. Routing results describe which errors leave the automated pathway and do not show that they are corrected.

**Uncertainty.** Confidence intervals are 95% percentile intervals from 2,000 bootstrap resamples of test rows. The same resamples are used for every method so that differences are paired. Each statistic is averaged over the five seeds within a resample, and the spread across seeds is reported separately.

### Is disagreement an artefact of SMOTE?

This is tested and not assumed. For versions with and without SMOTE, before and after calibration, we report:

1. the mean signed difference p_xgb - p_lr, which shows a systematic shift between the models
2. the AUC of disagreement for detecting errors
3. the same AUC after subtracting the validation set mean difference on the log-odds scale

The artefact explanation is supported if the shift is clearly larger with SMOTE and shrinks after calibration. If error detection also falls to about 0.5 after calibration, disagreement carried little beyond that shift.

## 8. Sensitivity checks

1. Without `HighChol`.
2. With duplicates removed as in the original system (17 columns).
3. With exact repeats removed (22 columns).
4. All rows kept, but people with identical inputs always placed in the same set. This tests whether shared patterns between train and test inflate results.
5. Another survey year if available. The 2021 questionnaire includes the blood pressure, cholesterol, fruit and vegetable sections, so 2021 is the first candidate. Whether its variables can be matched to 2015 is not yet checked.

Checks 1 to 4 repeat the primary comparisons with every step refitted.

## 9. Use of the test set

1. Test row numbers are written to a file when the split is made, and development scripts load only the other three sets.
2. All code is first run end to end with validation data standing in for the test set.
3. The code is committed, and one final script then runs every analysis above on the test set once.
4. If a bug forces a second run, both sets of results are kept and the reason is logged.

Every number in the paper must come from a file in `results/`.

## 10. Limitations to state in the paper

- All inputs and the outcome are self-reported, and the outcome is existing disease.
- The file has no missing values, so incomplete records appear to have been removed upstream. Those people may differ from the ones retained.
- The file has no survey weights, so results describe this sample and not the US population.
- The data are from 2015.

## Decisions for the author

Approving this draft accepts the defaults below.

| | Decision | Default |
|---|---|---|
| 1 | Threshold rule | At least 80% validation recall |
| 2 | Primary routing level | 20% |
| 3 | Split | 60/10/10/20 |
| 4 | Primary models | SMOTE-trained, as in the original system |

## Change log

| Date | Change | Reason |
|---|---|---|
| 2026-12-22 | First draft | |
| 2026-12-22 | Added results by risk band and false reassurance. Stated that model settings follow the original code | Review of the original application, before approval and before any model was trained |
| 2026-12-22 | Approved with the four defaults unchanged | Author's decision, before any model was trained |
