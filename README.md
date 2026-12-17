# ThermoSense — Infrared Thermography Temperature Regression

A GitHub-ready educational regression project using the UCI Infrared Thermography Temperature dataset (UCI dataset 925). The app explores how environmental conditions, demographic categories and facial thermal-image summary measurements relate to reference oral temperature. It compares **Linear Regression, Decision Tree and Random Forest** with train/CV/test R², Adjusted R² (with an explicit caveat), MAE and RMSE.

> **Safety and scope:** This is an educational analysis of an existing study dataset. It predicts recorded oral-thermometer readings, not core body temperature. It is not a clinical device, fever screener, diagnosis, or medical advice.

## Objective

Predict one selected response at a time: `aveOralF` (oral temperature measured in fast mode) or `aveOralM` (monitor mode). Predictors are the available environmental, demographic and facial thermal-summary features. The target columns and `SubjectID` are excluded from X to prevent target leakage and identifier memorization.

## Dataset

- **UCI:** [Infrared Thermography Temperature, dataset 925](https://archive.ics.uci.edu/dataset/925)
- **Official UCI data file:** [data.csv](https://archive.ics.uci.edu/static/public/925/data.csv)
- **Original open data host:** [PhysioNet Face and Oral Temperature Data](https://physionet.org/content/face-oral-temp-data/1.0.0/)
- 1,020 subjects, 33 predictor fields listed by UCI, two oral-temperature response columns. The downloaded CSV has two blank `Distance` values even though the UCI summary says no missing values; the model pipeline imputes them using the training-fold median.
- Citation: Wang, Q., Zhou, Y., Ghassemi, P., McBride, D., Casamento, J. P., & Pfefer, T. J. (2022). *Infrared Thermography for Measuring Elevated Body Temperature: Clinical Accuracy, Calibration, and Evaluation*. Sensors, 22(1), 215. https://doi.org/10.3390/s22010215
- Dataset citation: Wang, Q., Zhou, Y., Ghassemi, P., Chenna, D., Chen, M., Casamento, J., Pfefer, J., & McBride, D. (2023). *Facial and oral temperature data from a large set of human subject volunteers* (v1.0.0). PhysioNet. https://doi.org/10.13026/3bhc-9065
- PhysioNet lists the source as CC0 1.0 and asks users to cite the dataset and original publication. Keep those citations with any GitHub copy.

The bundled CSV is downloaded from UCI’s official `data.csv` URL. The original PhysioNet archive contains a broader collection of measurement files; this project analyzes the UCI tabular file.

## Challenges and project response

| Challenge | How the project addresses it |
|---|---|
| Strongly correlated thermal variables | Correlation matrix and top-pair report make redundancy visible. Linear Regression coefficient instability is explained. Correlation does not guarantee higher adjusted R². |
| Two related target columns | Select one target per training run. Both oral target columns are excluded from predictors. |
| Categorical fields | Age, Gender and Ethnicity are one-hot encoded in a scikit-learn pipeline. |
| Small, narrow target range | Uses a held-out test set and 5-fold CV; reports MAE/RMSE in degrees Celsius with R². |
| Different model complexity | Compares training, cross-validation and test scores; residual and actual-vs-predicted plots reveal overfit patterns. |
| Adjusted R² across unlike models | Shows it as requested, but flags the tree/forest value as a rough heuristic because ordinary adjusted R² assumes a meaningful parameter count and is not an inferential correction for ensembles. |
| Biomedical overclaim risk | Describes the outcome accurately as measured oral temperature and prominently restricts use to education/research. |

## Quick start

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

The app opens at the local URL displayed by Streamlit. The CSV is included, so no API key or live data fetch is required. You can optionally upload a compatible CSV with the same target/features.

## App screens

1. **Overview:** dataset size, feature count, target distribution, descriptive statistics and schema scan.
2. **Deep EDA:** missingness and duplicates, distributions, target relationships, correlation heatmap, top correlated pairs, IQR outlier flags and descriptive demographic segments.
3. **Model comparison:** 5-fold CV, train and held-out test R², Adjusted R², MAE, RMSE, actual-vs-predicted plot and residual spread; downloadable metrics and a fitted pipeline.
4. **Learn:** objective, challenges, solutions, leakage prevention and interpretation notes.

## Evaluation notes

- The default is a reproducible random 80/20 split and shuffled 5-fold CV on the training partition. You can change test fraction and random seed in the sidebar.
- Preprocessing lives inside each pipeline: numeric median imputation/scaling and categorical most-frequent imputation/one-hot encoding. It is fitted on training folds only.
- The model table ranks by mean 5-fold CV R². Test performance is reported separately.
- Adjusted R² is `1 − (1 − R²)(n − 1)/(n − p − 1)`, where `p` is the count of one-hot encoded input columns. It is conventional for linear-model parameter accounting. For trees and random forests, feature count is not effective model complexity; treat their Adjusted R² as a classroom heuristic, not a valid complexity correction.
- A strong R² can coexist with clinically unacceptable error. Always inspect MAE/RMSE in °C, residuals, subgroup performance, calibration, data provenance and external validation.

## Repository layout

```text
app.py
README.md
requirements.txt
.streamlit/config.toml
data/infrared_thermography_temperature.csv
notebooks/01_thermosense_eda_regression.ipynb
make_guide.py
THERMOSENSE_LEARNER_GUIDE.docx
```

## GitHub upload

Create a new public or private repository named `thermosense-infrared-temperature`. Extract this project ZIP, review the source/license citation, then commit and push the project folder. Do not add virtual environments, private data or secrets. The included data is public-domain-dedicated by PhysioNet CC0, but keep attribution and citations for reproducibility.

## Limitations

The dataset is a specific study cohort and device/protocol context. The CSV contains summary measurements rather than raw thermal images. Generalization to other devices, rooms, populations or workflows is not established by this project. Demographic associations do not establish causation. Model predictions must not be used for diagnosis, triage or treatment decisions.
