import pandas as pd

def analyze_dataframe(
    df: pd.DataFrame,
    operation: str,
    column: str | None = None,
    group_by: str | None = None,
    aggregation: str = "sum",
    limit: int = 10
) -> dict:

    if df.empty:
        raise ValueError("The dataset is empty.")

    if not 1 <= limit <= 100:
        raise ValueError("Limit must be between 1 and 100.")

    # 1. Dataset overview
    if operation == "summary":
        columns = []

        for name in df.columns:
            series = df[name]

            column_info = {
                "column": str(name),
                "dtype": str(series.dtype),
                "non_null_count": int(series.count()),
                "missing_count": int(series.isna().sum()),
                "unique_count": int(series.nunique())
            }

            if pd.api.types.is_numeric_dtype(series):
                if series.notna().any():
                    column_info["mean"] = float(series.mean())
                    column_info["median"] = float(series.median())
                    column_info["min"] = float(series.min())
                    column_info["max"] = float(series.max())

            columns.append(column_info)

        return {
            "operation": operation,
            "rows": len(df),
            "columns_count": len(df.columns),
            "columns": columns
        }

    # Validate requested columns for other operations.
    if column is not None and column not in df.columns:
        raise ValueError(f"Column '{column}' does not exist.")

    if group_by is not None and group_by not in df.columns:
        raise ValueError(f"Column '{group_by}' does not exist.")

    # 2. Count occurrences of distinct values.
    if operation == "value_counts":
        if column is None:
            raise ValueError(
                "The 'column' parameter is required for value_counts."
            )

        counts = (
            df[column]
            .value_counts(dropna=False)
            .head(limit)
        )

        return {
            "operation": operation,
            "column": column,
            "results": [
                {
                    "value": str(value),
                    "count": int(count)
                }
                for value, count in counts.items()
            ]
        }

    # 3. Group by a column and calculate an aggregation.
    if operation == "aggregate":
        if column is None or group_by is None:
            raise ValueError(
                "Both 'column' and 'group_by' are required "
                "for aggregate."
            )

        allowed_aggregations = {
            "sum", "mean", "median", "min", "max", "count"
        }

        if aggregation not in allowed_aggregations:
            raise ValueError(
                f"Aggregation must be one of "
                f"{sorted(allowed_aggregations)}."
            )

        if aggregation != "count" and not pd.api.types.is_numeric_dtype(
            df[column]
        ):
            raise ValueError(
                f"Column '{column}' must be numeric for "
                f"{aggregation}."
            )

        grouped = df.groupby(
            group_by, dropna=False
        )[column]

        result = getattr(grouped, aggregation)()

        result = (
            result.sort_values(ascending=False)
            .head(limit)
        )

        return {
            "operation": operation,
            "group_by": group_by,
            "column": column,
            "aggregation": aggregation,
            "results": [
                {
                    "group": str(group),
                    "value": (
                        float(value)
                        if pd.notna(value)
                        else None
                    )
                }
                for group, value in result.items()
            ]
        }

    # 4. Correlations between numeric columns.
    if operation == "correlation":
        numeric_df = df.select_dtypes(include="number")

        if numeric_df.shape[1] < 2:
            raise ValueError(
                "At least two numeric columns are required "
                "to calculate correlations."
            )

        correlation_df = numeric_df.corr()

        return {
            "operation": operation,
            "columns": [
                str(name) for name in correlation_df.columns
            ],
            "matrix": [
                [
                    float(value) if pd.notna(value) else None
                    for value in row
                ]
                for row in correlation_df.to_numpy()
            ]
        }

    raise ValueError(
        "Unsupported operation. Choose summary, value_counts, "
        "aggregate, or correlation."
    )
