from pathlib import Path
from typing import Dict, Any, List, Tuple, Optional
import polars as pl
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split

from app.core.config import settings
from app.services.storage_service import StorageService, LocalStorageService
from app.services.ml.model_factory import ModelFactory
from app.services.ml.preprocessor import PreprocessingPipelineBuilder
from app.services.ml.evaluator import Evaluator


class MLTrainingService:
    def __init__(self, storage_service: Optional[StorageService] = None):
        self.storage_service = storage_service or LocalStorageService()

    def train_and_evaluate(
        self,
        storage_path: str,
        file_type: str,
        problem_type: str,
        target_column: str,
        feature_columns: List[str],
        model_type: str,
        model_parameters: Dict[str, Any],
        preprocessing_config: Dict[str, Any]
    ) -> Tuple[Dict[str, Any], Optional[Dict[str, Any]]]:

        # 1. Resolve dataset file path
        abs_file_path = self.storage_service.get_path(storage_path)
        if not abs_file_path.exists():
            raise ValueError(f"Dataset file missing from storage at path: {storage_path}")

        # 2. Load dataset into Pandas dataframe for ML pipeline
        try:
            if file_type == "csv":
                df = pl.read_csv(abs_file_path, ignore_errors=True).to_pandas()
            elif file_type == "parquet":
                df = pl.read_parquet(abs_file_path).to_pandas()
            else:
                df = pd.read_csv(abs_file_path)
        except Exception as exc:
            raise ValueError(f"Failed to load dataset for ML training: {str(exc)}")

        # 3. Check training row limits
        row_count = len(df)
        if row_count > settings.MAX_TRAINING_ROWS:
            raise ValueError(
                f"Dataset contains {row_count:,} rows, which exceeds maximum allowed "
                f"development training limit ({settings.MAX_TRAINING_ROWS:,} rows)."
            )

        # 4. Target & Features validation
        if target_column not in df.columns:
            raise ValueError(f"Target column '{target_column}' not found in dataset.")

        if target_column in feature_columns:
            raise ValueError(f"Target column '{target_column}' cannot be included in feature columns list.")

        missing_features = [f for f in feature_columns if f not in df.columns]
        if missing_features:
            raise ValueError(f"Feature columns {missing_features} not found in dataset.")

        # Drop rows where target is null
        clean_df = df.dropna(subset=[target_column])
        if len(clean_df) == 0:
            raise ValueError(f"Target column '{target_column}' contains only null values.")

        X = clean_df[feature_columns]
        y = clean_df[target_column]

        # Problem type specific target validations
        p_type = problem_type.lower().strip()
        if p_type == "classification":
            unique_targets = y.nunique()
            if unique_targets < 2:
                raise ValueError(
                    f"Classification target '{target_column}' must have at least 2 distinct classes. "
                    f"Found: {unique_targets}"
                )
        elif p_type == "regression":
            if not pd.api.types.is_numeric_dtype(y):
                try:
                    y = pd.to_numeric(y)
                except Exception:
                    raise ValueError(f"Regression target '{target_column}' must be numeric.")

        # 5. Train / Test Split configuration
        test_size = float(preprocessing_config.get("test_size", 0.20))
        random_state = int(preprocessing_config.get("random_state", 42))
        averaging_strategy = str(preprocessing_config.get("averaging_strategy", "macro"))

        # Classification stratification check
        stratify_param = None
        if p_type == "classification":
            class_counts = y.value_counts()
            if (class_counts >= 2).all() and len(clean_df) >= 10:
                stratify_param = y

        X_train, X_test, y_train, y_test = train_test_split(
            X,
            y,
            test_size=test_size,
            random_state=random_state,
            stratify=stratify_param
        )

        # 6. Fit Preprocessing Pipeline ONLY on X_train (No Data Leakage!)
        X_train_proc, X_test_proc, preprocessor = PreprocessingPipelineBuilder.build_and_fit(
            X_train, X_test
        )

        # 7. Model Factory & Fitting
        model = ModelFactory.validate_and_create(
            problem_type=p_type,
            model_type=model_type,
            parameters=model_parameters,
            random_state=random_state
        )

        model.fit(X_train_proc, y_train.to_numpy())

        # 8. Evaluation
        y_pred = model.predict(X_test_proc)

        fitted_artifact = {
            "preprocessor": preprocessor,
            "model": model,
            "feature_columns": feature_columns,
            "target_column": target_column,
            "problem_type": p_type,
            "model_type": model_type,
        }

        if p_type == "classification":
            y_prob = None
            if hasattr(model, "predict_proba"):
                try:
                    y_prob = model.predict_proba(X_test_proc)
                except Exception:
                    y_prob = None

            metrics, cm_data = Evaluator.evaluate_classification(
                y_test=y_test.to_numpy(),
                y_pred=y_pred,
                y_prob=y_prob,
                averaging_strategy=averaging_strategy
            )
            return metrics, cm_data, fitted_artifact

        else:  # Regression
            metrics = Evaluator.evaluate_regression(
                y_test=y_test.to_numpy(),
                y_pred=y_pred
            )
            return metrics, None, fitted_artifact

