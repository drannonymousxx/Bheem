import math
from pathlib import Path
from typing import Dict, Any, List, Tuple
import polars as pl
import pandas as pd


class ProfilerService:
    @staticmethod
    def validate_file_content(file_path: Path, file_type: str) -> None:
        """Validates file format by checking structure and magic bytes to reject executables/binaries."""
        if not file_path.exists():
            raise ValueError(f"File not found on disk at {file_path}")

        file_size = file_path.stat().st_size
        if file_size == 0:
            raise ValueError("Uploaded file is empty (0 bytes).")

        # Read first 4 bytes for magic bytes check
        with open(file_path, "rb") as f:
            header = f.read(4)

        # Reject executables (.exe / MZ header)
        if header.startswith(b"MZ"):
            raise ValueError("Binary executable files (.exe / .dll) are strictly forbidden.")

        # Reject ELF binaries
        if header.startswith(b"\x7fELF"):
            raise ValueError("Executable binary files are strictly forbidden.")

        # Reject Zip / compressed archives
        if header.startswith(b"PK\x03\x04"):
            raise ValueError("Archive/compressed files (.zip) are not supported as raw datasets.")

        if file_type == "parquet":
            if not header.startswith(b"PAR1") and not header.startswith(b"PA1"):
                raise ValueError("Invalid Parquet file: Missing 'PAR1' magic header bytes.")
        elif file_type == "csv":
            # Attempt to read first line to verify CSV text structure
            try:
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    first_line = f.readline()
                if not first_line or "\0" in first_line:
                    raise ValueError("Invalid CSV file: Contains binary null bytes.")
            except Exception as e:
                raise ValueError(f"Invalid CSV text encoding or format: {str(e)}")
        else:
            raise ValueError(f"Unsupported file format: '{file_type}'")

    @classmethod
    def profile_dataset(cls, file_path: Path, file_type: str) -> Dict[str, Any]:
        """Profiles dataset using Polars with Pandas fallback, returning bounded statistics & quality score."""
        cls.validate_file_content(file_path, file_type)

        df_polars = None
        df_pandas = None

        # Try Polars first
        try:
            if file_type == "csv":
                df_polars = pl.read_csv(file_path, ignore_errors=True, n_threads=4)
            elif file_type == "parquet":
                df_polars = pl.read_parquet(file_path)
        except Exception:
            # Fallback to Pandas if Polars fails
            try:
                if file_type == "csv":
                    df_pandas = pd.read_csv(file_path, on_bad_lines="skip")
                elif file_type == "parquet":
                    df_pandas = pd.read_parquet(file_path)
            except Exception as exc:
                raise ValueError(f"Failed to parse dataset file: {str(exc)}")

        if df_polars is not None:
            return cls._profile_polars(df_polars)
        elif df_pandas is not None:
            return cls._profile_pandas(df_pandas)
        else:
            raise ValueError("Dataset parsing produced no valid dataframe.")

    @classmethod
    def _profile_polars(cls, df: pl.DataFrame) -> Dict[str, Any]:
        row_count = df.height
        column_count = df.width

        if row_count == 0 or column_count == 0:
            raise ValueError("Dataset cannot be empty (0 rows or 0 columns).")

        # Duplicate rows count
        duplicate_rows = row_count - df.unique().height
        duplicate_pct = round((duplicate_rows / row_count) * 100.0, 2) if row_count > 0 else 0.0

        # Missing cells count
        null_counts_series = df.null_count()
        total_missing_cells = sum(null_counts_series.row(0))
        total_cells = row_count * column_count
        missing_pct = round((total_missing_cells / total_cells) * 100.0, 2) if total_cells > 0 else 0.0

        columns_profile = []
        issues = []
        warnings = []

        constant_cols_count = 0
        high_cardinality_text_cols_count = 0

        # Bound columns processed to top 50 columns
        col_names = df.columns[:50]

        for col_name in col_names:
            series = df[col_name]
            null_count = series.null_count()
            null_percentage = round((null_count / row_count) * 100.0, 2)
            unique_count = series.n_unique()
            unique_percentage = round((unique_count / row_count) * 100.0, 2) if row_count > 0 else 0.0

            dtype_str = str(series.dtype).lower()
            is_numeric = series.dtype.is_numeric()

            numeric_stats = None
            top_values = None

            if is_numeric and row_count > null_count:
                non_null_s = series.drop_nulls()
                min_val = non_null_s.min()
                max_val = non_null_s.max()
                mean_val = non_null_s.mean()
                median_val = non_null_s.median()
                std_val = non_null_s.std()

                numeric_stats = {
                    "min": float(min_val) if min_val is not None and not math.isnan(min_val) else None,
                    "max": float(max_val) if max_val is not None and not math.isnan(max_val) else None,
                    "mean": round(float(mean_val), 4) if mean_val is not None and not math.isnan(mean_val) else None,
                    "median": round(float(median_val), 4) if median_val is not None and not math.isnan(median_val) else None,
                    "std": round(float(std_val), 4) if std_val is not None and not math.isnan(std_val) else None,
                }
            else:
                # Bounded top 10 values for categorical / text columns
                if row_count > null_count:
                    value_counts = series.drop_nulls().value_counts().sort("count", descending=True).head(10)
                    top_values = [
                        {"value": str(r[col_name]), "count": int(r["count"])}
                        for r in value_counts.to_dicts()
                    ]

            # Quality rules checking
            if unique_count == 1:
                constant_cols_count += 1
                issues.append({
                    "type": "constant_column",
                    "severity": "warning",
                    "message": f"Column '{col_name}' has constant value across all rows (0 variance).",
                    "location": f"Column: {col_name}"
                })

            if not is_numeric and unique_percentage > 90.0 and row_count > 20:
                high_cardinality_text_cols_count += 1
                warnings.append(f"Column '{col_name}' exhibits high cardinality ({unique_percentage}% unique values).")

            if null_percentage > 25.0:
                issues.append({
                    "type": "high_missing_values",
                    "severity": "warning",
                    "message": f"Column '{col_name}' has {null_percentage}% missing values.",
                    "location": f"Column: {col_name}"
                })

            columns_profile.append({
                "name": col_name,
                "data_type": "numeric" if is_numeric else "categorical",
                "missing_count": null_count,
                "missing_percentage": null_percentage,
                "unique_count": unique_count,
                "unique_percentage": unique_percentage,
                "numeric_stats": numeric_stats,
                "top_values": top_values,
            })

        if duplicate_rows > 0:
            issues.append({
                "type": "duplicate_rows",
                "severity": "warning" if duplicate_pct < 10.0 else "error",
                "message": f"Dataset contains {duplicate_rows} duplicate rows ({duplicate_pct}%).",
                "location": "Dataset-level"
            })

        # Deterministic Quality Score calculation
        quality_score, quality_rating = cls._calculate_quality_score(
            missing_pct=missing_pct,
            duplicate_pct=duplicate_pct,
            constant_cols_count=constant_cols_count,
            high_cardinality_count=high_cardinality_text_cols_count
        )

        return {
            "summary": {
                "row_count": row_count,
                "column_count": column_count,
                "duplicate_rows": duplicate_rows,
                "duplicate_percentage": duplicate_pct,
                "total_missing_cells": total_missing_cells,
                "missing_percentage": missing_pct,
                "quality_score": quality_score,
                "quality_rating": quality_rating,
                "issues": issues,
                "warnings": warnings,
            },
            "columns": columns_profile
        }

    @classmethod
    def _profile_pandas(cls, df: pd.DataFrame) -> Dict[str, Any]:
        row_count = len(df)
        column_count = len(df.columns)

        if row_count == 0 or column_count == 0:
            raise ValueError("Dataset cannot be empty (0 rows or 0 columns).")

        duplicate_rows = int(df.duplicated().sum())
        duplicate_pct = round((duplicate_rows / row_count) * 100.0, 2) if row_count > 0 else 0.0

        total_missing_cells = int(df.isna().sum().sum())
        total_cells = row_count * column_count
        missing_pct = round((total_missing_cells / total_cells) * 100.0, 2) if total_cells > 0 else 0.0

        columns_profile = []
        issues = []
        warnings = []

        constant_cols_count = 0
        high_cardinality_text_cols_count = 0

        col_names = list(df.columns)[:50]

        for col_name in col_names:
            series = df[col_name]
            null_count = int(series.isna().sum())
            null_percentage = round((null_count / row_count) * 100.0, 2)
            unique_count = int(series.nunique(dropna=True))
            unique_percentage = round((unique_count / row_count) * 100.0, 2) if row_count > 0 else 0.0

            is_numeric = pd.api.types.is_numeric_dtype(series)

            numeric_stats = None
            top_values = None

            if is_numeric and row_count > null_count:
                non_null_s = series.dropna()
                numeric_stats = {
                    "min": float(non_null_s.min()) if not non_null_s.empty else None,
                    "max": float(non_null_s.max()) if not non_null_s.empty else None,
                    "mean": round(float(non_null_s.mean()), 4) if not non_null_s.empty else None,
                    "median": round(float(non_null_s.median()), 4) if not non_null_s.empty else None,
                    "std": round(float(non_null_s.std()), 4) if len(non_null_s) > 1 else 0.0,
                }
            else:
                if row_count > null_count:
                    vc = series.value_counts(dropna=True).head(10)
                    top_values = [
                        {"value": str(k), "count": int(v)}
                        for k, v in vc.items()
                    ]

            if unique_count == 1:
                constant_cols_count += 1
                issues.append({
                    "type": "constant_column",
                    "severity": "warning",
                    "message": f"Column '{col_name}' has constant value across all rows (0 variance).",
                    "location": f"Column: {col_name}"
                })

            if not is_numeric and unique_percentage > 90.0 and row_count > 20:
                high_cardinality_text_cols_count += 1
                warnings.append(f"Column '{col_name}' exhibits high cardinality ({unique_percentage}% unique values).")

            columns_profile.append({
                "name": str(col_name),
                "data_type": "numeric" if is_numeric else "categorical",
                "missing_count": null_count,
                "missing_percentage": null_percentage,
                "unique_count": unique_count,
                "unique_percentage": unique_percentage,
                "numeric_stats": numeric_stats,
                "top_values": top_values,
            })

        quality_score, quality_rating = cls._calculate_quality_score(
            missing_pct=missing_pct,
            duplicate_pct=duplicate_pct,
            constant_cols_count=constant_cols_count,
            high_cardinality_count=high_cardinality_text_cols_count
        )

        return {
            "summary": {
                "row_count": row_count,
                "column_count": column_count,
                "duplicate_rows": duplicate_rows,
                "duplicate_percentage": duplicate_pct,
                "total_missing_cells": total_missing_cells,
                "missing_percentage": missing_pct,
                "quality_score": quality_score,
                "quality_rating": quality_rating,
                "issues": issues,
                "warnings": warnings,
            },
            "columns": columns_profile
        }

    @staticmethod
    def _calculate_quality_score(
        missing_pct: float,
        duplicate_pct: float,
        constant_cols_count: int,
        high_cardinality_count: int
    ) -> Tuple[float, str]:
        """Calculates a 100% deterministic quality score (0-100) based on measurable properties."""
        score = 100.0
        
        # Missingness deduction (up to 40 points)
        score -= (missing_pct / 100.0) * 40.0
        
        # Duplicates deduction (up to 30 points)
        score -= (duplicate_pct / 100.0) * 30.0

        # Constant columns deduction (5 points per constant column)
        score -= (constant_cols_count * 5.0)

        # High cardinality text columns deduction (5 points per column)
        score -= (high_cardinality_count * 5.0)

        score = max(0.0, min(100.0, round(score, 1)))

        if score >= 90.0:
            rating = "Excellent"
        elif score >= 75.0:
            rating = "Good"
        elif score >= 50.0:
            rating = "Fair"
        else:
            rating = "Poor"

        return score, rating
