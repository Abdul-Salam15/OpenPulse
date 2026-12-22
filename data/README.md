# Dataset

The dataset is not committed. Download it from Kaggle and save the CSV as `data/brfss2015.csv`.

- Name: Heart Disease Health Indicators Dataset, by Alex Teboul
- Page: https://www.kaggle.com/datasets/alexteboul/heart-disease-health-indicators-dataset
- File inside the archive: `heart_disease_health_indicators_BRFSS2015.csv`
- Size: 22,738,147 bytes
- SHA-256: `953fb23bb131736d7879539a071d3f6d1eaae8d4867ab05335d0ba89b94d5f99`

The original system stored its copy as `brfss2022.csv`. That name is wrong. See section 1 of `PROTOCOL.md`.

To check a copy, including the old one, compare its SHA-256 with the value above:

```bash
sha256sum data/brfss2015.csv
```

On macOS use `shasum -a 256`, and on Windows use `certutil -hashfile <file> SHA256`.
