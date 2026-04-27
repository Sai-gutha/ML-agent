"""
Auto ML Agent — Main Entry Point

Usage:
    python main.py --dataset data/titanic.csv --target Survived
    python main.py --dataset data/house_prices.csv --target SalePrice --task regression
    python main.py --dataset data/iris.csv --target species --no-tune
"""

import argparse
import logging
import sys
import pandas as pd
from agent import AutoMLPipeline


def setup_logging(verbose: bool = False):
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
        datefmt="%H:%M:%S",
        level=level,
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler("outputs/automl.log", mode="w"),
        ],
    )


def parse_args():
    parser = argparse.ArgumentParser(
        description="Auto ML Agent — Automatically build ML pipelines from CSV datasets",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --dataset data/titanic.csv --target Survived
  python main.py --dataset data/house_prices.csv --target SalePrice --task regression
  python main.py --dataset data/iris.csv --target species --no-tune --cv 3
        """,
    )
    parser.add_argument("--dataset", required=True, help="Path to CSV dataset")
    parser.add_argument("--target", required=True, help="Target column name")
    parser.add_argument(
        "--task", choices=["auto", "classification", "regression"],
        default="auto", help="Task type (default: auto-detect)"
    )
    parser.add_argument("--test-size", type=float, default=0.2, help="Test split ratio (default: 0.2)")
    parser.add_argument("--cv", type=int, default=5, help="Cross-validation folds (default: 5)")
    parser.add_argument("--no-tune", action="store_true", help="Skip hyperparameter tuning")
    parser.add_argument("--scale", choices=["standard", "minmax"], default="standard",
                        help="Scaling method (default: standard)")
    parser.add_argument("--output-dir", default="outputs", help="Directory for model/metrics output")
    parser.add_argument("--reports-dir", default="reports", help="Directory for HTML reports")
    parser.add_argument("--verbose", action="store_true", help="Enable debug logging")
    return parser.parse_args()


def main():
    import os
    os.makedirs("outputs", exist_ok=True)
    os.makedirs("reports", exist_ok=True)

    args = parse_args()
    setup_logging(args.verbose)
    logger = logging.getLogger(__name__)

    logger.info(f"Loading dataset: {args.dataset}")
    try:
        df = pd.read_csv(args.dataset)
    except FileNotFoundError:
        print(f"\n[ERROR] Dataset not found: {args.dataset}")
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] Failed to load dataset: {e}")
        sys.exit(1)

    logger.info(f"Dataset loaded. Shape: {df.shape}")
    print(f"\n  Dataset: {args.dataset} | Shape: {df.shape} | Target: {args.target}")

    if args.target not in df.columns:
        print(f"\n[ERROR] Target column '{args.target}' not found.")
        print(f"  Available columns: {list(df.columns)}")
        sys.exit(1)

    pipeline = AutoMLPipeline(
        target_col=args.target,
        task_type=args.task,
        test_size=args.test_size,
        cv_folds=args.cv,
        tune=not args.no_tune,
        scale_method=args.scale,
        output_dir=args.output_dir,
        reports_dir=args.reports_dir,
    )

    try:
        report = pipeline.run(df)
        logger.info("Pipeline completed successfully.")
        return report
    except KeyboardInterrupt:
        print("\n[INTERRUPTED] Pipeline cancelled by user.")
        sys.exit(0)
    except Exception as e:
        logger.exception(f"Pipeline failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
