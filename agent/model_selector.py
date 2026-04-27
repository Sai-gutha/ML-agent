"""
Model Selection Module
Auto-detects task type and evaluates multiple candidate models via cross-validation.
"""

import numpy as np
import pandas as pd
from sklearn.model_selection import cross_val_score, StratifiedKFold, KFold
from sklearn.linear_model import LogisticRegression, Ridge, Lasso, LinearRegression
from sklearn.ensemble import (
    RandomForestClassifier, RandomForestRegressor,
    GradientBoostingClassifier, GradientBoostingRegressor,
)
from sklearn.svm import SVC, SVR
from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
import logging

logger = logging.getLogger(__name__)

CLASSIFICATION_MODELS = {
    "LogisticRegression": LogisticRegression(max_iter=1000, random_state=42),
    "RandomForest": RandomForestClassifier(n_estimators=100, random_state=42),
    "GradientBoosting": GradientBoostingClassifier(n_estimators=100, random_state=42),
    "SVM": SVC(probability=True, random_state=42),
    "KNN": KNeighborsClassifier(n_neighbors=5),
    "DecisionTree": DecisionTreeClassifier(random_state=42),
}

REGRESSION_MODELS = {
    "LinearRegression": LinearRegression(),
    "Ridge": Ridge(alpha=1.0),
    "Lasso": Lasso(alpha=0.1, max_iter=2000),
    "RandomForest": RandomForestRegressor(n_estimators=100, random_state=42),
    "GradientBoosting": GradientBoostingRegressor(n_estimators=100, random_state=42),
    "SVR": SVR(),
    "KNN": KNeighborsRegressor(n_neighbors=5),
    "DecisionTree": DecisionTreeRegressor(random_state=42),
}


class ModelSelector:
    def __init__(self, task_type: str = "auto", cv_folds: int = 5):
        self.task_type = task_type
        self.cv_folds = cv_folds
        self.results: list = []
        self.best_model_name: str = ""
        self.best_model = None
        self.best_score: float = -np.inf

    def detect_task(self, y: pd.Series) -> str:
        n_unique = y.nunique()
        if y.dtype == object or n_unique <= 20:
            return "classification"
        return "regression"

    def select(self, X: pd.DataFrame, y: pd.Series) -> tuple:
        if self.task_type == "auto":
            self.task_type = self.detect_task(y)

        logger.info(f"Task detected: {self.task_type}")

        models = CLASSIFICATION_MODELS if self.task_type == "classification" else REGRESSION_MODELS
        metric = "f1_weighted" if self.task_type == "classification" else "r2"
        cv = (
            StratifiedKFold(n_splits=self.cv_folds, shuffle=True, random_state=42)
            if self.task_type == "classification"
            else KFold(n_splits=self.cv_folds, shuffle=True, random_state=42)
        )

        logger.info(f"Evaluating {len(models)} models with {self.cv_folds}-fold CV ({metric})...")

        for name, model in models.items():
            try:
                scores = cross_val_score(model, X, y, cv=cv, scoring=metric, n_jobs=-1)
                mean_score = scores.mean()
                std_score = scores.std()
                self.results.append({
                    "model": name,
                    "mean_score": round(mean_score, 4),
                    "std_score": round(std_score, 4),
                    "scores": scores.tolist(),
                })
                logger.info(f"  {name}: {mean_score:.4f} ± {std_score:.4f}")

                if mean_score > self.best_score:
                    self.best_score = mean_score
                    self.best_model_name = name
                    self.best_model = model
            except Exception as e:
                logger.warning(f"  {name} failed: {e}")

        self.results.sort(key=lambda x: x["mean_score"], reverse=True)
        logger.info(f"\nBest model: {self.best_model_name} (score={self.best_score:.4f})")
        return self.best_model_name, self.best_model

    def get_leaderboard(self) -> pd.DataFrame:
        return pd.DataFrame(self.results)[["model", "mean_score", "std_score"]]
