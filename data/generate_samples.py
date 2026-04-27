"""
Generate sample datasets for demonstration.
Run: python data/generate_samples.py
"""

import numpy as np
import pandas as pd
from sklearn.datasets import (
    load_iris, load_breast_cancer, load_diabetes, fetch_california_housing
)

np.random.seed(42)


def make_titanic_like():
    n = 891
    survived = np.random.choice([0, 1], n, p=[0.62, 0.38])
    pclass = np.where(survived == 1, np.random.choice([1, 2, 3], n, p=[0.45, 0.35, 0.20]),
                      np.random.choice([1, 2, 3], n, p=[0.15, 0.25, 0.60]))
    sex = np.random.choice(["male", "female"], n, p=[0.65, 0.35])
    age = np.where(np.random.rand(n) < 0.2, np.nan,
                   np.clip(np.random.normal(29.7, 14.5, n), 0.42, 80))
    sibsp = np.random.choice([0, 1, 2, 3, 4, 5, 8], n, p=[0.68, 0.23, 0.05, 0.02, 0.01, 0.005, 0.005])
    parch = np.random.choice([0, 1, 2, 3, 4, 5, 6], n, p=[0.76, 0.13, 0.09, 0.005, 0.005, 0.005, 0.005])
    fare = np.where(np.random.rand(n) < 0.01, np.nan,
                    np.clip(np.random.exponential(32, n), 0, 512))
    embarked_vals = np.random.choice(["S", "C", "Q"], n, p=[0.72, 0.19, 0.09]).astype(object)
    nan_mask = np.random.rand(n) < 0.02
    embarked_vals[nan_mask] = np.nan
    embarked = embarked_vals

    df = pd.DataFrame({
        "PassengerId": range(1, n + 1),
        "Survived": survived,
        "Pclass": pclass,
        "Name": [f"Passenger_{i}" for i in range(n)],
        "Sex": sex,
        "Age": age,
        "SibSp": sibsp,
        "Parch": parch,
        "Ticket": [f"TICKET_{i}" for i in range(n)],
        "Fare": fare,
        "Cabin": pd.array([np.nan if np.random.rand() < 0.77 else f"C{i}" for i in range(n)], dtype=object),
        "Embarked": embarked,
    })
    return df


def make_iris():
    data = load_iris(as_frame=True)
    df = data.frame.copy()
    df["target"] = data.target_names[df["target"]]
    df.columns = [c.replace(" (cm)", "").replace(" ", "_") for c in df.columns]
    # Inject some noise
    for col in df.select_dtypes(include="number").columns:
        mask = np.random.rand(len(df)) < 0.05
        df.loc[mask, col] = np.nan
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    return df


def make_breast_cancer():
    data = load_breast_cancer(as_frame=True)
    df = data.frame.copy()
    df["target"] = df["target"].map({0: "malignant", 1: "benign"})
    return df


def make_diabetes():
    data = load_diabetes(as_frame=True)
    df = data.frame.copy()
    df.rename(columns={"target": "disease_progression"}, inplace=True)
    return df


if __name__ == "__main__":
    import os
    os.makedirs("data", exist_ok=True)

    datasets = {
        "titanic.csv": make_titanic_like(),
        "iris.csv": make_iris(),
        "breast_cancer.csv": make_breast_cancer(),
        "diabetes.csv": make_diabetes(),
    }

    for fname, df in datasets.items():
        path = f"data/{fname}"
        df.to_csv(path, index=False)
        print(f"Created {path} — shape: {df.shape}")

    print("\nAll sample datasets generated.")
