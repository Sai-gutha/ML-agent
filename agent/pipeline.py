"""
Pipeline Orchestrator
Ties together: DataCleaner → ModelSelector → ModelTrainer → Evaluator
"""

import logging
import pandas as pd
from sklearn.model_selection import train_test_split

from .data_cleaner import DataCleaner
from .model_selector import ModelSelector
from .trainer import ModelTrainer
from .evaluator import Evaluator

logger = logging.getLogger(__name__)


class AutoMLPipeline:
    def __init__(
        self,
        target_col: str,
        task_type: str = "auto",
        test_size: float = 0.2,
        cv_folds: int = 5,
        tune: bool = True,
        scale_method: str = "standard",
        output_dir: str = "outputs",
        reports_dir: str = "reports",
    ):
        self.target_col = target_col
        self.task_type = task_type
        self.test_size = test_size
        self.cv_folds = cv_folds
        self.tune = tune
        self.output_dir = output_dir
        self.reports_dir = reports_dir

        self.cleaner = DataCleaner(target_col=target_col, scale_method=scale_method)
        self.selector = ModelSelector(task_type=task_type, cv_folds=cv_folds)
        self.trainer: ModelTrainer | None = None
        self.evaluator: Evaluator | None = None

        self.pipeline_report: dict = {}

    def run(self, df: pd.DataFrame) -> dict:
        self._banner("AUTO ML AGENT — PIPELINE START")

        # ── 1. Data Cleaning ──────────────────────────────────────────────
        self._step("STEP 1 — DATA CLEANING")
        df_clean = self.cleaner.fit_transform(df)
        self.pipeline_report["cleaning"] = self.cleaner.get_report()

        # ── 2. Split ──────────────────────────────────────────────────────
        self._step("STEP 2 — TRAIN / TEST SPLIT")
        X = df_clean.drop(columns=[self.target_col])
        y = df_clean[self.target_col]
        feature_names = X.columns.tolist()

        stratify = y if (self.selector.detect_task(y) == "classification" and y.nunique() < 50) else None
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=self.test_size, random_state=42, stratify=stratify
        )
        logger.info(f"Train: {X_train.shape}, Test: {X_test.shape}")
        self.pipeline_report["split"] = {
            "train_size": len(X_train),
            "test_size": len(X_test),
            "n_features": X_train.shape[1],
        }

        # ── 3. Model Selection ────────────────────────────────────────────
        self._step("STEP 3 — MODEL SELECTION")
        best_name, best_model = self.selector.select(X_train, y_train)
        detected_task = self.selector.task_type
        leaderboard = self.selector.get_leaderboard()
        print("\n  Model Leaderboard:")
        print(leaderboard.to_string(index=False))
        self.pipeline_report["model_selection"] = {
            "task_type": detected_task,
            "best_model": best_name,
            "best_cv_score": self.selector.best_score,
            "leaderboard": leaderboard.to_dict("records"),
        }

        # ── 4. Training ───────────────────────────────────────────────────
        self._step("STEP 4 — MODEL TRAINING")
        self.trainer = ModelTrainer(
            task_type=detected_task, output_dir=self.output_dir, tune=self.tune
        )
        trained_model = self.trainer.train(best_model, best_name, X_train, y_train)
        self.pipeline_report["training"] = self.trainer.get_report()

        # ── 5. Evaluation ─────────────────────────────────────────────────
        self._step("STEP 5 — EVALUATION")
        self.evaluator = Evaluator(
            task_type=detected_task, output_dir=self.output_dir, reports_dir=self.reports_dir
        )
        metrics = self.evaluator.evaluate(trained_model, X_test, y_test, best_name, feature_names)
        self.pipeline_report["evaluation"] = {k: v for k, v in metrics.items() if k != "classification_report"}

        self._banner("PIPELINE COMPLETE")
        print(f"\n  Reports -> {self.reports_dir}/report.html")
        print(f"  Model   -> {self.output_dir}/{best_name}_model.pkl")
        print(f"  Metrics -> {self.output_dir}/metrics.json\n")

        return self.pipeline_report

    def predict(self, df: pd.DataFrame) -> pd.Series:
        if self.trainer is None or self.trainer.trained_model is None:
            raise RuntimeError("Pipeline has not been run yet. Call .run() first.")
        df_clean = self.cleaner.transform(df)
        X = df_clean.drop(columns=[self.target_col], errors="ignore")
        return pd.Series(self.trainer.trained_model.predict(X))

    @staticmethod
    def _banner(text: str):
        line = "=" * 60
        print(f"\n{line}\n  {text}\n{line}", flush=True)

    @staticmethod
    def _step(text: str):
        print(f"\n{'-' * 60}")
        print(f"  {text}")
        print(f"{'-' * 60}", flush=True)
