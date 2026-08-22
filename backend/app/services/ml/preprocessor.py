from typing import List, Tuple
import pandas as pd
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline


class PreprocessingPipelineBuilder:
    @staticmethod
    def build_and_fit(
        X_train: pd.DataFrame,
        X_test: pd.DataFrame
    ) -> Tuple[np.ndarray, np.ndarray, ColumnTransformer]:
        """Fits preprocessing pipeline ONLY on X_train to prevent test set data leakage."""
        numeric_features = list(X_train.select_dtypes(include=[np.number]).columns)
        categorical_features = [col for col in X_train.columns if col not in numeric_features]

        transformers = []

        if numeric_features:
            numeric_transformer = Pipeline(steps=[
                ("imputer", SimpleImputer(strategy="mean")),
                ("scaler", StandardScaler()),
            ])
            transformers.append(("num", numeric_transformer, numeric_features))

        if categorical_features:
            categorical_transformer = Pipeline(steps=[
                ("imputer", SimpleImputer(strategy="most_frequent")),
                ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
            ])
            transformers.append(("cat", categorical_transformer, categorical_features))

        if not transformers:
            raise ValueError("No valid numeric or categorical features available for preprocessing.")

        preprocessor = ColumnTransformer(transformers=transformers)

        # FIT ONLY ON X_train (No Data Leakage!)
        X_train_processed = preprocessor.fit_transform(X_train)
        # TRANSFORM X_test using fitted parameters
        X_test_processed = preprocessor.transform(X_test)

        return X_train_processed, X_test_processed, preprocessor
