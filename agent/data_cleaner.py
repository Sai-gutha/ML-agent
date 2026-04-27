"""
Data Cleaning Module
Handles: missing values, outliers, encoding, scaling, type inference
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler, MinMaxScaler
from sklearn.impute import SimpleImputer
import logging

logger = logging.getLogger(__name__)


class DataCleaner:
    def __init__(self, target_col: str, scale_method: str = "standard"):
        self.target_col = target_col
        self.scale_method = scale_method
        self.label_encoders: dict = {}
        self.scaler = None
        self.imputer_num = None
        self.imputer_cat = None
        self.num_cols: list = []
        self.cat_cols: list = []
        self.feature_cols: list = []
        self.cleaning_report: dict = {}

    def fit_transform(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        logger.info(f"Starting data cleaning. Shape: {df.shape}")

        df = self._drop_high_null_cols(df)
        df = self._drop_duplicates(df)
        df = self._infer_and_convert_types(df)
        df = self._handle_outliers(df)
        df = self._impute_missing(df, fit=True)
        df = self._encode_categoricals(df, fit=True)
        df = self._scale_numericals(df, fit=True)

        self.cleaning_report["final_shape"] = df.shape
        logger.info(f"Cleaning complete. Final shape: {df.shape}")
        return df

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        df = self._impute_missing(df, fit=False)
        df = self._encode_categoricals(df, fit=False)
        df = self._scale_numericals(df, fit=False)
        return df

    def _drop_high_null_cols(self, df: pd.DataFrame, threshold: float = 0.6) -> pd.DataFrame:
        null_pct = df.isnull().mean()
        drop_cols = null_pct[null_pct > threshold].index.tolist()
        if drop_cols:
            logger.info(f"Dropping high-null columns (>{threshold*100}%): {drop_cols}")
            df.drop(columns=drop_cols, inplace=True)
        self.cleaning_report["dropped_high_null"] = drop_cols
        return df

    def _drop_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:
        before = len(df)
        df.drop_duplicates(inplace=True)
        dropped = before - len(df)
        self.cleaning_report["duplicates_removed"] = dropped
        if dropped:
            logger.info(f"Removed {dropped} duplicate rows.")
        return df

    def _infer_and_convert_types(self, df: pd.DataFrame) -> pd.DataFrame:
        for col in df.columns:
            if col == self.target_col:
                continue
            if df[col].dtype == object:
                try:
                    df[col] = pd.to_numeric(df[col])
                except (ValueError, TypeError):
                    pass
        return df

    def _handle_outliers(self, df: pd.DataFrame, z_threshold: float = 3.5) -> pd.DataFrame:
        num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        if self.target_col in num_cols:
            num_cols.remove(self.target_col)

        clipped = 0
        for col in num_cols:
            col_data = df[col].dropna()
            if len(col_data) == 0:
                continue
            median = col_data.median()
            mad = np.median(np.abs(col_data - median))
            if mad == 0:
                continue
            z_scores = 0.6745 * (df[col] - median) / mad
            outlier_mask = np.abs(z_scores) > z_threshold
            lower = col_data.quantile(0.01)
            upper = col_data.quantile(0.99)
            df.loc[outlier_mask, col] = df.loc[outlier_mask, col].clip(lower, upper)
            clipped += outlier_mask.sum()

        self.cleaning_report["outliers_clipped"] = int(clipped)
        logger.info(f"Clipped {clipped} outlier values using modified Z-score.")
        return df

    def _impute_missing(self, df: pd.DataFrame, fit: bool = True) -> pd.DataFrame:
        self.num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        self.cat_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()

        feature_num = [c for c in self.num_cols if c != self.target_col]
        feature_cat = [c for c in self.cat_cols if c != self.target_col]

        if feature_num:
            if fit:
                self.imputer_num = SimpleImputer(strategy="median")
                df[feature_num] = self.imputer_num.fit_transform(df[feature_num])
            else:
                df[feature_num] = self.imputer_num.transform(df[feature_num])

        if feature_cat:
            if fit:
                self.imputer_cat = SimpleImputer(strategy="most_frequent")
                df[feature_cat] = self.imputer_cat.fit_transform(df[feature_cat])
            else:
                df[feature_cat] = self.imputer_cat.transform(df[feature_cat])

        missing_after = df.isnull().sum().sum()
        self.cleaning_report["missing_after_imputation"] = int(missing_after)
        return df

    def _encode_categoricals(self, df: pd.DataFrame, fit: bool = True) -> pd.DataFrame:
        cat_features = [c for c in self.cat_cols if c != self.target_col]

        for col in cat_features:
            if col not in df.columns:
                continue
            if fit:
                le = LabelEncoder()
                df[col] = le.fit_transform(df[col].astype(str))
                self.label_encoders[col] = le
            else:
                if col in self.label_encoders:
                    le = self.label_encoders[col]
                    df[col] = df[col].astype(str).map(
                        lambda x, le=le: le.transform([x])[0] if x in le.classes_ else -1
                    )

        # Encode target if classification (string labels)
        if self.target_col in df.columns and df[self.target_col].dtype == object:
            if fit:
                le = LabelEncoder()
                df[self.target_col] = le.fit_transform(df[self.target_col].astype(str))
                self.label_encoders[self.target_col] = le
            else:
                if self.target_col in self.label_encoders:
                    le = self.label_encoders[self.target_col]
                    df[self.target_col] = df[self.target_col].astype(str).map(
                        lambda x, le=le: le.transform([x])[0] if x in le.classes_ else -1
                    )

        return df

    def _scale_numericals(self, df: pd.DataFrame, fit: bool = True) -> pd.DataFrame:
        feature_num = [c for c in self.num_cols if c != self.target_col]

        if not feature_num:
            return df

        if fit:
            self.scaler = StandardScaler() if self.scale_method == "standard" else MinMaxScaler()
            df[feature_num] = self.scaler.fit_transform(df[feature_num])
        else:
            df[feature_num] = self.scaler.transform(df[feature_num])

        return df

    def get_report(self) -> dict:
        return self.cleaning_report
