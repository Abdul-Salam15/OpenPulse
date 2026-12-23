# OpenPulse

Experiments for the paper *OpenPulse: Confidence Tiers and Safety-Aware Routing for Heart Disease Screening from Self-Reported Data*, by Abdul-Salam Adebayo.

The study asks whether confidence tiers identify the predictions a heart disease screening model is likely to get wrong, and whether calibration improves them.

OpenPulse was previously named CardioXAI. The original application is at https://github.com/Abdul-Salam15/CardioXAI and is not modified here.

## Status

The data have been inspected and the author approved `PROTOCOL.md` on 2026-12-22. No model has been trained in this repository.

## Contents

| Path | Purpose |
|---|---|
| `PROTOCOL.md` | Analysis plan, fixed before the test set is used |
| `data/README.md` | Where the dataset comes from and how to get it |
| `scripts/inspect_data.py` | Records size, columns, checksum, outcome rate and duplicates |
| `results/data_inspection.json` | Output of that script |
| `scripts/common.py` | Shared settings, and loading of the development sets |
| `scripts/make_splits.py` | Creates the data splits once |
| `scripts/check_splits.py` | Checks the splits against the protocol |
| `splits/` | Row numbers of each set, without any survey answers |
| `results/split_check.json` | Output of the split check |
| `CHECKLIST.md` | Progress through the project |
| `AI_ASSISTANCE.md` | Log of AI assistance for the disclosure statement |

## Reproduce the inspection

After placing the data as described in `data/README.md`:

```bash
pip install -r requirements.txt
```

```bash
python scripts/inspect_data.py data/brfss2015.csv
```

This is research code and not a medical device.
