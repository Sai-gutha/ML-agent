# Auto ML Agent

An end-to-end automated machine learning pipeline that takes a raw CSV dataset and produces a trained model, evaluation metrics, visualizations, and an HTML report — with zero manual feature engineering or model configuration required.

---

## Features

| Step | What it does |
|------|-------------|
| **Data Cleaning** | Drops high-null columns, removes duplicates, infers types, clips outliers (modified Z-score), imputes missing values (median/mode), encodes categoricals, scales numerics |
| **Model Selection** | Auto-detects task type (classification / regression), benchmarks 6–8 candidate models via k-fold cross-validation, ranks them in a leaderboard |
| **Training** | Trains the best model with optional RandomizedSearchCV hyperparameter tuning |
| **Evaluation** | Computes accuracy/F1/ROC-AUC (classification) or R²/RMSE/MAE (regression), generates plots, saves a self-contained HTML report |

---

## Project Structure

```
auto_ml_agent/
├── main.py                  # CLI entry point
├── agent/
│   ├── pipeline.py          # Orchestrator — ties all steps together
│   ├── data_cleaner.py      # Step 1: data cleaning & preprocessing
│   ├── model_selector.py    # Step 2: cross-validation model leaderboard
│   ├── trainer.py           # Step 3: training + hyperparameter tuning
│   └── evaluator.py         # Step 4: metrics, plots, HTML report
├── data/
│   ├── generate_samples.py  # Generates demo datasets
│   ├── titanic.csv          # Classification demo
│   ├── iris.csv             # Multi-class demo
│   ├── breast_cancer.csv    # Binary classification demo
│   └── diabetes.csv         # Regression demo
├── outputs/                 # Trained model (.pkl), metrics.json, plots
├── reports/                 # report.html (open in browser)
└── requirements.txt
```

---

## Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Generate sample datasets (optional)

```bash
python data/generate_samples.py
```

### 3. Run the pipeline

```bash
# Classification
python main.py --dataset data/titanic.csv --target Survived

# Regression
python main.py --dataset data/diabetes.csv --target disease_progression

# Multi-class with custom settings
python main.py --dataset data/iris.csv --target target --cv 10 --scale minmax

# Skip hyperparameter tuning for a fast run
python main.py --dataset data/breast_cancer.csv --target target --no-tune
```

### 4. View results

- Open `reports/report.html` in a browser for the full visual report
- Check `outputs/metrics.json` for raw metrics
- Load `outputs/<ModelName>_model.pkl` to use the trained model

---

## CLI Reference

| Flag | Default | Description |
|------|---------|-------------|
| `--dataset` | required | Path to input CSV |
| `--target` | required | Name of the target column |
| `--task` | `auto` | `auto` / `classification` / `regression` |
| `--test-size` | `0.2` | Fraction of data for testing |
| `--cv` | `5` | Cross-validation folds |
| `--no-tune` | off | Skip hyperparameter tuning |
| `--scale` | `standard` | `standard` (Z-score) or `minmax` |
| `--output-dir` | `outputs` | Directory for model & metrics |
| `--reports-dir` | `reports` | Directory for HTML report |
| `--verbose` | off | Enable DEBUG logging |

---

## Example Output

```
============================================================
  AUTO ML AGENT — PIPELINE START
============================================================

  STEP 1 — DATA CLEANING
  Starting data cleaning. Shape: (891, 12)
  Dropping high-null columns (>60%): ['Cabin']
  Clipped 46 outlier values using modified Z-score.
  Cleaning complete. Final shape: (891, 11)

  STEP 2 — TRAIN / TEST SPLIT
  Train: (712, 10), Test: (179, 10)

  STEP 3 — MODEL SELECTION
  Task detected: classification
  Evaluating 6 models with 5-fold CV (f1_weighted)...

    Model Leaderboard:
               model  mean_score  std_score
  LogisticRegression      0.7421     0.0142
        RandomForest      0.7280     0.0098
    GradientBoosting      0.7155     0.0113

  STEP 4 — MODEL TRAINING
  Hyperparameter tuning (20 iterations, f1_weighted)...
  Best params: {'C': 10, 'solver': 'lbfgs'}

  STEP 5 — EVALUATION

  EVALUATION METRICS
  accuracy           0.7542
  f1_weighted        0.7498
  roc_auc            0.8201

  Reports -> reports/report.html
  Model   -> outputs/LogisticRegression_model.pkl
  Metrics -> outputs/metrics.json
```

---

## Models Evaluated

**Classification:** Logistic Regression, Random Forest, Gradient Boosting, SVM, KNN, Decision Tree

**Regression:** Linear Regression, Ridge, Lasso, Random Forest, Gradient Boosting, SVR, KNN, Decision Tree

---

## Using the Trained Model

```python
import pickle
import pandas as pd

with open("outputs/LogisticRegression_model.pkl", "rb") as f:
    model = pickle.load(f)

# Note: pass preprocessed features (same as training)
predictions = model.predict(X_new)
```

Or use the pipeline directly for end-to-end prediction:

```python
from agent import AutoMLPipeline

pipeline = AutoMLPipeline(target_col="Survived")
pipeline.run(train_df)

# Predict on new data (auto-applies same cleaning/encoding)
predictions = pipeline.predict(new_df)
```

---

## Tech Stack

- **Python 3.10+**
- **pandas** — data manipulation
- **scikit-learn** — models, preprocessing, evaluation
- **matplotlib / seaborn** — visualizations

---

*Built as a demonstration of automated ML pipeline engineering.*
