import pandas as pd

def normalize_numeric_text(series: pd.Series) -> pd.Series:
    """Remove common formatting from text that represents numbers."""
    return (
        series.astype("string")
        .str.strip()
        .str.replace(r"[$,]", "", regex=True)
        .str.replace("%", "", regex=False)
    )

def clean_dataset(
    df: pd.DataFrame,
    remove_duplicates: bool = False,
    fill_numeric_missing: bool = False,
    invalid_numeric_values: str = "keep"
) -> tuple[pd.DataFrame, dict]:

    if invalid_numeric_values not in {
        "keep", "coerce", "skip_column"
    }:
        raise ValueError(
            "invalid_numeric_values must be 'keep', "
            "'coerce', or 'skip_column'."
        )

    cleaned_df = df.copy()

    report = {
        "duplicate_rows_removed": 0,
        "numeric_columns_converted": {},
        "invalid_values_handled": {},
        "missing_values_filled": {},
        "rows_before": len(df)
    }

    # 1. Inspect text columns that may contain numbers.
    text_columns = cleaned_df.select_dtypes(
        include=["object", "string"]
    ).columns

    for column in text_columns:
        original = cleaned_df[column]
        non_missing = original.dropna()

        if non_missing.empty:
            continue

        normalized = normalize_numeric_text(non_missing)
        converted = pd.to_numeric(
            normalized, errors="coerce"
        )

        numeric_count = int(converted.notna().sum())
        total_count = len(non_missing)
        numeric_ratio = numeric_count / total_count

        # Only consider columns that are mostly numeric-looking.
        if numeric_count < 2 or numeric_ratio < 0.5:
            continue

        normalized_full = normalize_numeric_text(original)
        converted_full = pd.to_numeric(
            normalized_full, errors="coerce"
        )

        invalid_mask = original.notna() & converted_full.isna()
        invalid_count = int(invalid_mask.sum())

        # 2. Handle columns with invalid non-empty values.
        if invalid_count > 0:
            if invalid_numeric_values in {"keep", "skip_column"}:
                report["invalid_values_handled"][str(column)] = {
                    "count": invalid_count,
                    "strategy": invalid_numeric_values,
                    "examples": [
                        str(value)
                        for value in original[invalid_mask].head(5)
                    ]
                }

                continue

            # "coerce": invalid values become missing values.
            cleaned_df[column] = converted_full

            report["invalid_values_handled"][str(column)] = {
                "count": invalid_count,
                "strategy": "coerce",
                "examples": [
                    str(value)
                    for value in original[invalid_mask].head(5)
                ]
            }

            report["numeric_columns_converted"][str(column)] = {
                "method": "numeric text conversion",
                "values_converted": numeric_count
            }

        else:
            # All non-empty values can be converted.
            cleaned_df[column] = converted_full

            report["numeric_columns_converted"][str(column)] = {
                "method": "numeric text conversion",
                "values_converted": numeric_count
            }

    # 3. Remove duplicate rows if requested.
    if remove_duplicates:
        before = len(cleaned_df)
        cleaned_df = cleaned_df.drop_duplicates()
        report["duplicate_rows_removed"] = (
            before - len(cleaned_df)
        )

    # 4. Fill missing numeric values with the median.
    if fill_numeric_missing:
        numeric_columns = cleaned_df.select_dtypes(
            include="number"
        ).columns

        for column in numeric_columns:
            missing_count = int(
                cleaned_df[column].isna().sum()
            )

            if missing_count == 0:
                continue

            median_value = cleaned_df[column].median()

            # An entirely missing column has no median.
            if pd.isna(median_value):
                continue

            cleaned_df[column] = cleaned_df[column].fillna(
                median_value
            )

            report["missing_values_filled"][str(column)] = {
                "count": missing_count,
                "method": "median",
                "value": float(median_value)
            }

    report["rows_after"] = len(cleaned_df)

    return cleaned_df, report