import numpy as np
from typing import Dict, Any, List, Optional, Tuple
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    mean_absolute_error,
    mean_squared_error,
    r2_score,
)


class Evaluator:
    @staticmethod
    def evaluate_classification(
        y_test: np.ndarray,
        y_pred: np.ndarray,
        y_prob: Optional[np.ndarray] = None,
        averaging_strategy: str = "macro"
    ) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        # Unique classes
        unique_classes = np.unique(np.concatenate([y_test, y_pred]))
        labels = [str(c) for c in unique_classes]

        avg = "binary" if len(unique_classes) == 2 else averaging_strategy

        acc = float(accuracy_score(y_test, y_pred))
        prec = float(precision_score(y_test, y_pred, average=avg, zero_division=0))
        rec = float(recall_score(y_test, y_pred, average=avg, zero_division=0))
        f1 = float(f1_score(y_test, y_pred, average=avg, zero_division=0))

        # ROC-AUC Calculation with fallback to None
        roc_auc_val: Optional[float] = None
        if y_prob is not None:
            try:
                if len(unique_classes) == 2:
                    # Binary classification
                    prob_col = y_prob[:, 1] if y_prob.ndim == 2 and y_prob.shape[1] == 2 else y_prob
                    roc_auc_val = float(roc_auc_score(y_test, prob_col))
                else:
                    # Multiclass classification (One-vs-Rest)
                    roc_auc_val = float(roc_auc_score(y_test, y_prob, multi_class="ovr", average=avg))
            except Exception:
                roc_auc_val = None

        metrics = {
            "accuracy": round(acc, 4),
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "f1_score": round(f1, 4),
            "roc_auc": round(roc_auc_val, 4) if roc_auc_val is not None else None,
        }

        # Confusion Matrix
        cm = confusion_matrix(y_test, y_pred, labels=unique_classes)
        cm_data = {
            "labels": labels,
            "matrix": cm.tolist()
        }

        return metrics, cm_data

    @staticmethod
    def evaluate_regression(y_test: np.ndarray, y_pred: np.ndarray) -> Dict[str, Any]:
        mae = float(mean_absolute_error(y_test, y_pred))
        mse = float(mean_squared_error(y_test, y_pred))
        rmse = float(np.sqrt(mse))
        r2 = float(r2_score(y_test, y_pred))

        return {
            "mae": round(mae, 4),
            "mse": round(mse, 4),
            "rmse": round(rmse, 4),
            "r2_score": round(r2, 4),
        }
