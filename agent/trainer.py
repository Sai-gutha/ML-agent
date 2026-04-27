"""
Training Module
Trains the selected model with optional hyperparameter tuning and saves the artifact.
"""

import os
import pickle
import logging
import numpy as np
import pandas as pd
from sklearn.model_selection import RandomizedSearchCV, StratifiedKFold, KFold
from sklearn.linear_model import LogisticRegression, Ridge, Lasso, LinearRegression
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor, GradientBoostingClassifier, GradientBoostingRegressor
from sklearn.svm import SVC, SVR
from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor

logger = logging.getLogger(__name__)

PARAM_GRIDS = {
    "LogisticRegression": {"C": [0.01, 0.1, 1, 10, 100], "solver": ["lbfgs", "liblinear"]},
    "RandomForest": {"n_estimators": [50, 100, 200], "max_depth": [None, 5, 10, 20], "min_samples_split": [2, 5, 10]},
    "GradientBoosting": {"n_estimators": [50, 100, 200], "learning_rate": [0.01, 0.05, 0.1, 0.2], "max_depth": [3, 5, 7]},
    "SVM": {"C": [0.1, 1, 10], "kernel": ["rbf", "linear"], "gamma": ["scale", "auto"]},
    "SVR": {"C": [0.1, 1, 10], "kernel": ["rbf", "linear"], "gamma": ["scale", "auto"]},
    "KNN": {"n_neighbors": [3, 5, 7, 10, 15], "weights": ["uniform", "distance"]},
    "DecisionTree": {"max_depth": [None, 5, 10, 20], "min_samples_split": [2, 5, 10]},
    "Ridge": {"alpha": [0.01, 0.1, 1, 10, 100]},
    "Lasso": {"alpha": [0.001, 0.01, 0.1, 1, 10]},
    "LinearRegression": {},
}


class ModelTrainer:
    def __init__(self, task_type: str, output_dir: str = "outputs", tune: bool = True):
        self.task_type = task_type
        self.output_dir = output_dir
        self.tune = tune
        self.trained_model = None
        self.best_params: dict = {}
        self.training_report: dict = {}
        os.makedirs(output_dir, exist_ok=True)

    def train(self, model, model_name: str, X_train: pd.DataFrame, y_train: pd.Series):
        logger.info(f"Training {model_name}...")

        if self.tune and model_name in PARAM_GRIDS and PARAM_GRIDS[model_name]:
            model = self._tune(model, model_name, X_train, y_train)
        else:
            logger.info("  Skipping hyperparameter tuning (no params or tune=False).")
            model.fit(X_train, y_train)

        self.trained_model = model
        self.training_report["model_name"] = model_name
        self.training_report["best_params"] = self.best_params
        self.training_report["n_train_samples"] = len(X_train)
        self.training_report["n_features"] = X_train.shape[1]

        self._save_model(model_name)
        logger.info(f"Model saved to {self.output_dir}/ ({model_name}_model.pkl)")
        return model

    def _tune(self, model, model_name: str, X, y):
        param_grid = PARAM_GRIDS.get(model_name, {})
        metric = "f1_weighted" if self.task_type == "classification" else "r2"
        cv = (
            StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
            if self.task_type == "classification"
            else KFold(n_splits=5, shuffle=True, random_state=42)
        )

        n_iter = min(20, self._count_combinations(param_grid))
        logger.info(f"  Hyperparameter tuning ({n_iter} iterations, {metric})...")

        search = RandomizedSearchCV(
            model, param_distributions=param_grid,
            n_iter=n_iter, cv=cv, scoring=metric,
            n_jobs=-1, random_state=42, verbose=0,
        )
        search.fit(X, y)
        self.best_params = search.best_params_
        logger.info(f"  Best params: {self.best_params}")
        return search.best_estimator_

    def _count_combinations(self, param_grid: dict) -> int:
        total = 1
        for v in param_grid.values():
            total *= len(v)
        return total

    def _save_model(self, model_name: str):
        path = os.path.join(self.output_dir, f"{model_name}_model.pkl")
        with open(path, "wb") as f:
            pickle.dump(self.trained_model, f)

    @staticmethod
    def load_model(path: str):
        with open(path, "rb") as f:
            return pickle.load(f)

    def get_report(self) -> dict:
        return self.training_report
