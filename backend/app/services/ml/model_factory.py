from typing import Dict, Any, Tuple
from sklearn.base import BaseEstimator
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor


class ModelFactory:
    ALLOWED_CLASSIFICATION_MODELS = {
        "logistic_regression",
        "random_forest_classifier",
        "random_forest",
    }

    ALLOWED_REGRESSION_MODELS = {
        "linear_regression",
        "random_forest_regressor",
    }

    @classmethod
    def validate_and_create(
        cls,
        problem_type: str,
        model_type: str,
        parameters: Dict[str, Any],
        random_state: int = 42
    ) -> BaseEstimator:
        p_type = problem_type.lower().strip()
        m_type = model_type.lower().strip()

        if p_type == "classification":
            if m_type not in cls.ALLOWED_CLASSIFICATION_MODELS:
                raise ValueError(
                    f"Invalid model_type '{model_type}' for classification. "
                    f"Supported models: {list(cls.ALLOWED_CLASSIFICATION_MODELS)}"
                )
            return cls._create_classification_model(m_type, parameters, random_state)

        elif p_type == "regression":
            if m_type not in cls.ALLOWED_REGRESSION_MODELS:
                raise ValueError(
                    f"Invalid model_type '{model_type}' for regression. "
                    f"Supported models: {list(cls.ALLOWED_REGRESSION_MODELS)}"
                )
            return cls._create_regression_model(m_type, parameters, random_state)

        else:
            raise ValueError(f"Invalid problem_type '{problem_type}'. Supported: 'classification', 'regression'.")

    @classmethod
    def _create_classification_model(
        cls, m_type: str, params: Dict[str, Any], random_state: int
    ) -> BaseEstimator:
        if m_type == "logistic_regression":
            c_val = params.get("C", 1.0)
            max_iter_val = params.get("max_iter", 1000)

            if not isinstance(c_val, (int, float)) or c_val <= 0:
                raise ValueError("Logistic Regression parameter 'C' must be a positive number.")
            if not isinstance(max_iter_val, int) or max_iter_val <= 0:
                raise ValueError("Logistic Regression parameter 'max_iter' must be a positive integer.")

            return LogisticRegression(
                C=float(c_val),
                max_iter=int(max_iter_val),
                random_state=random_state,
                solver="lbfgs"
            )

        elif m_type in ["random_forest_classifier", "random_forest"]:
            n_est = params.get("n_estimators", 100)
            max_d = params.get("max_depth", None)

            if not isinstance(n_est, int) or n_est <= 0:
                raise ValueError("Random Forest parameter 'n_estimators' must be a positive integer.")
            if max_d is not None and (not isinstance(max_d, int) or max_d <= 0):
                raise ValueError("Random Forest parameter 'max_depth' must be a positive integer or None.")

            return RandomForestClassifier(
                n_estimators=int(n_est),
                max_depth=int(max_d) if max_d is not None else None,
                random_state=random_state
            )

        raise ValueError(f"Unsupported classification model: {m_type}")

    @classmethod
    def _create_regression_model(
        cls, m_type: str, params: Dict[str, Any], random_state: int
    ) -> BaseEstimator:
        if m_type == "linear_regression":
            return LinearRegression()

        elif m_type == "random_forest_regressor":
            n_est = params.get("n_estimators", 100)
            max_d = params.get("max_depth", None)

            if not isinstance(n_est, int) or n_est <= 0:
                raise ValueError("Random Forest parameter 'n_estimators' must be a positive integer.")
            if max_d is not None and (not isinstance(max_d, int) or max_d <= 0):
                raise ValueError("Random Forest parameter 'max_depth' must be a positive integer or None.")

            return RandomForestRegressor(
                n_estimators=int(n_est),
                max_depth=int(max_d) if max_d is not None else None,
                random_state=random_state
            )

        raise ValueError(f"Unsupported regression model: {m_type}")
