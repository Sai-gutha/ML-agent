"""
Evaluation Module
Generates comprehensive metrics, plots, and an HTML report.
"""

import os
import json
import logging
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

from sklearn.metrics import (
    accuracy_score, f1_score, precision_score, recall_score,
    roc_auc_score, classification_report, confusion_matrix,
    mean_squared_error, mean_absolute_error, r2_score,
)

logger = logging.getLogger(__name__)


class Evaluator:
    def __init__(self, task_type: str, output_dir: str = "outputs", reports_dir: str = "reports"):
        self.task_type = task_type
        self.output_dir = output_dir
        self.reports_dir = reports_dir
        self.metrics: dict = {}
        self.plot_paths: list = []
        os.makedirs(output_dir, exist_ok=True)
        os.makedirs(reports_dir, exist_ok=True)

    def evaluate(self, model, X_test: pd.DataFrame, y_test: pd.Series,
                 model_name: str, feature_names: list) -> dict:
        y_pred = model.predict(X_test)

        if self.task_type == "classification":
            self.metrics = self._classification_metrics(model, X_test, y_test, y_pred)
        else:
            self.metrics = self._regression_metrics(y_test, y_pred)

        self.metrics["model_name"] = model_name
        self.metrics["n_test_samples"] = len(y_test)
        self.metrics["timestamp"] = datetime.now().isoformat()

        self._save_metrics()
        self._generate_plots(model, X_test, y_test, y_pred, model_name, feature_names)
        self._generate_html_report(model_name)

        logger.info("Evaluation complete.")
        self._print_summary()
        return self.metrics

    def _classification_metrics(self, model, X_test, y_test, y_pred) -> dict:
        m = {
            "accuracy": round(accuracy_score(y_test, y_pred), 4),
            "f1_weighted": round(f1_score(y_test, y_pred, average="weighted", zero_division=0), 4),
            "precision_weighted": round(precision_score(y_test, y_pred, average="weighted", zero_division=0), 4),
            "recall_weighted": round(recall_score(y_test, y_pred, average="weighted", zero_division=0), 4),
            "classification_report": classification_report(y_test, y_pred, zero_division=0),
        }
        try:
            if hasattr(model, "predict_proba"):
                y_prob = model.predict_proba(X_test)
                if y_prob.shape[1] == 2:
                    m["roc_auc"] = round(roc_auc_score(y_test, y_prob[:, 1]), 4)
                else:
                    m["roc_auc"] = round(roc_auc_score(y_test, y_prob, multi_class="ovr", average="weighted"), 4)
        except Exception:
            pass
        return m

    def _regression_metrics(self, y_test, y_pred) -> dict:
        mse = mean_squared_error(y_test, y_pred)
        return {
            "r2_score": round(r2_score(y_test, y_pred), 4),
            "rmse": round(np.sqrt(mse), 4),
            "mae": round(mean_absolute_error(y_test, y_pred), 4),
            "mse": round(mse, 4),
        }

    def _save_metrics(self):
        path = os.path.join(self.output_dir, "metrics.json")
        save_data = {k: v for k, v in self.metrics.items() if k != "classification_report"}
        with open(path, "w") as f:
            json.dump(save_data, f, indent=2)

    def _generate_plots(self, model, X_test, y_test, y_pred, model_name, feature_names):
        if self.task_type == "classification":
            self._plot_confusion_matrix(y_test, y_pred, model_name)
            if hasattr(model, "predict_proba") and len(np.unique(y_test)) == 2:
                self._plot_roc_curve(model, X_test, y_test, model_name)
        else:
            self._plot_actual_vs_predicted(y_test, y_pred, model_name)
            self._plot_residuals(y_test, y_pred, model_name)

        self._plot_feature_importance(model, feature_names, model_name)

    def _plot_confusion_matrix(self, y_test, y_pred, model_name):
        cm = confusion_matrix(y_test, y_pred)
        fig, ax = plt.subplots(figsize=(8, 6))
        sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", ax=ax)
        ax.set_title(f"Confusion Matrix — {model_name}", fontsize=14, fontweight="bold")
        ax.set_xlabel("Predicted")
        ax.set_ylabel("Actual")
        path = os.path.join(self.output_dir, "confusion_matrix.png")
        fig.savefig(path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        self.plot_paths.append(("Confusion Matrix", path))
        logger.info(f"  Saved confusion matrix -> {path}")

    def _plot_roc_curve(self, model, X_test, y_test, model_name):
        from sklearn.metrics import roc_curve, auc
        y_prob = model.predict_proba(X_test)[:, 1]
        fpr, tpr, _ = roc_curve(y_test, y_prob)
        roc_auc = auc(fpr, tpr)

        fig, ax = plt.subplots(figsize=(8, 6))
        ax.plot(fpr, tpr, color="#4C72B0", lw=2, label=f"ROC curve (AUC = {roc_auc:.4f})")
        ax.plot([0, 1], [0, 1], "k--", lw=1)
        ax.set_xlim([0, 1])
        ax.set_ylim([0, 1.05])
        ax.set_xlabel("False Positive Rate")
        ax.set_ylabel("True Positive Rate")
        ax.set_title(f"ROC Curve — {model_name}", fontsize=14, fontweight="bold")
        ax.legend(loc="lower right")
        path = os.path.join(self.output_dir, "roc_curve.png")
        fig.savefig(path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        logger.info(f"  Saved ROC curve -> {path}")
        self.plot_paths.append(("ROC Curve", path))

    def _plot_actual_vs_predicted(self, y_test, y_pred, model_name):
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.scatter(y_test, y_pred, alpha=0.5, color="#4C72B0", edgecolors="white", s=40)
        mn, mx = min(y_test.min(), y_pred.min()), max(y_test.max(), y_pred.max())
        ax.plot([mn, mx], [mn, mx], "r--", lw=2, label="Perfect prediction")
        ax.set_xlabel("Actual")
        ax.set_ylabel("Predicted")
        ax.set_title(f"Actual vs Predicted — {model_name}", fontsize=14, fontweight="bold")
        ax.legend()
        path = os.path.join(self.output_dir, "actual_vs_predicted.png")
        fig.savefig(path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        logger.info(f"  Saved actual vs predicted -> {path}")
        self.plot_paths.append(("Actual vs Predicted", path))

    def _plot_residuals(self, y_test, y_pred, model_name):
        residuals = np.array(y_test) - np.array(y_pred)
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        axes[0].scatter(y_pred, residuals, alpha=0.5, color="#DD8452", edgecolors="white", s=40)
        axes[0].axhline(0, color="red", linestyle="--", lw=2)
        axes[0].set_xlabel("Predicted")
        axes[0].set_ylabel("Residual")
        axes[0].set_title("Residuals vs Predicted")
        axes[1].hist(residuals, bins=30, color="#4C72B0", edgecolor="white")
        axes[1].set_xlabel("Residual")
        axes[1].set_ylabel("Count")
        axes[1].set_title("Residual Distribution")
        fig.suptitle(f"Residual Analysis — {model_name}", fontsize=14, fontweight="bold")
        path = os.path.join(self.output_dir, "residuals.png")
        fig.savefig(path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        logger.info(f"  Saved residuals -> {path}")
        self.plot_paths.append(("Residual Analysis", path))

    def _plot_feature_importance(self, model, feature_names, model_name):
        importances = None
        if hasattr(model, "feature_importances_"):
            importances = model.feature_importances_
        elif hasattr(model, "coef_"):
            coef = model.coef_
            importances = np.abs(coef.flatten() if coef.ndim > 1 else coef)

        if importances is None or len(importances) != len(feature_names):
            return

        fi = pd.Series(importances, index=feature_names).sort_values(ascending=False).head(20)
        fig, ax = plt.subplots(figsize=(10, max(5, len(fi) * 0.4)))
        fi[::-1].plot(kind="barh", ax=ax, color="#4C72B0", edgecolor="white")
        ax.set_title(f"Feature Importance — {model_name}", fontsize=14, fontweight="bold")
        ax.set_xlabel("Importance")
        plt.tight_layout()
        path = os.path.join(self.output_dir, "feature_importance.png")
        fig.savefig(path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        logger.info(f"  Saved feature importance -> {path}")
        self.plot_paths.append(("Feature Importance", path))

    def _generate_html_report(self, model_name: str):
        plots_html = ""
        for title, path in self.plot_paths:
            rel_path = os.path.relpath(path, self.reports_dir)
            plots_html += f"""
            <div class="plot-card">
                <h3>{title}</h3>
                <img src="{rel_path}" alt="{title}">
            </div>"""

        metrics_rows = ""
        skip = {"classification_report", "model_name", "timestamp", "n_test_samples"}
        for k, v in self.metrics.items():
            if k in skip:
                continue
            metrics_rows += f"<tr><td>{k}</td><td><strong>{v}</strong></td></tr>"

        clf_report = self.metrics.get("classification_report", "")
        clf_section = f"<h2>Classification Report</h2><pre>{clf_report}</pre>" if clf_report else ""

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>AutoML Report — {model_name}</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: 'Segoe UI', sans-serif; background: #f0f2f5; color: #1a1a2e; }}
  header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 40px; text-align: center; }}
  header h1 {{ font-size: 2.2rem; margin-bottom: 8px; }}
  header p {{ opacity: 0.85; font-size: 1rem; }}
  .container {{ max-width: 1100px; margin: 40px auto; padding: 0 20px; }}
  .card {{ background: white; border-radius: 12px; padding: 28px; margin-bottom: 28px; box-shadow: 0 2px 12px rgba(0,0,0,0.08); }}
  h2 {{ font-size: 1.4rem; margin-bottom: 16px; color: #667eea; border-bottom: 2px solid #f0f2f5; padding-bottom: 8px; }}
  table {{ width: 100%; border-collapse: collapse; }}
  th, td {{ padding: 10px 14px; text-align: left; border-bottom: 1px solid #f0f2f5; }}
  th {{ background: #f8f9ff; font-weight: 600; color: #667eea; }}
  tr:hover {{ background: #fafbff; }}
  .plots-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(440px, 1fr)); gap: 24px; }}
  .plot-card {{ background: white; border-radius: 12px; padding: 20px; box-shadow: 0 2px 12px rgba(0,0,0,0.08); }}
  .plot-card h3 {{ font-size: 1rem; margin-bottom: 12px; color: #764ba2; }}
  .plot-card img {{ width: 100%; border-radius: 8px; }}
  pre {{ background: #f8f9ff; padding: 16px; border-radius: 8px; font-size: 0.85rem; overflow-x: auto; line-height: 1.6; }}
  footer {{ text-align: center; padding: 24px; color: #888; font-size: 0.85rem; }}
  .badge {{ display: inline-block; background: #667eea; color: white; padding: 4px 12px; border-radius: 20px; font-size: 0.8rem; margin-right: 8px; }}
</style>
</head>
<body>
<header>
  <h1>Auto ML Agent — Evaluation Report</h1>
  <p>
    <span class="badge">{model_name}</span>
    <span class="badge">{self.task_type.title()}</span>
    <span class="badge">{self.metrics.get('n_test_samples', '?')} test samples</span>
  </p>
  <p style="margin-top:10px; opacity:0.75;">{self.metrics.get('timestamp', '')}</p>
</header>

<div class="container">
  <div class="card">
    <h2>Performance Metrics</h2>
    <table>
      <tr><th>Metric</th><th>Value</th></tr>
      {metrics_rows}
    </table>
  </div>

  {f'<div class="card">{clf_section}</div>' if clf_section else ""}

  <div class="card">
    <h2>Visualizations</h2>
    <div class="plots-grid">{plots_html}</div>
  </div>
</div>

<footer>Generated by Auto ML Agent &mdash; Built with scikit-learn & pandas</footer>
</body>
</html>"""

        path = os.path.join(self.reports_dir, "report.html")
        with open(path, "w") as f:
            f.write(html)
        logger.info(f"  HTML report -> {path}")

    def _print_summary(self):
        print("\n" + "=" * 60)
        print("  EVALUATION METRICS")
        print("=" * 60)
        skip = {"classification_report", "model_name", "timestamp"}
        for k, v in self.metrics.items():
            if k not in skip:
                print(f"  {k:<30} {v}")
        print("=" * 60)
