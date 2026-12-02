import pandas as pd

def assess_severity(count: int, total: int) -> str:
    if total <= 0 or count <= 0:
        return "low"
    percentage = (count / total) * 100
    if percentage >= 20:
        return "high"
    elif percentage >= 5:
        return "medium"
    else:
        return "low"

def detect_numeric_text(values: pd.Series) -> dict | None:
    """Detect text columns that mostly contain formatted numbers."""
    values = values.dropna()
    if values.empty:
        return None

    text_values = values.astype(str).str.strip()
    
    # Remove common numeric formatting.
    normalized = (
        text_values
        .str.replace(r"[$,]", "", regex=True)
        .str.replace("%", "", regex=False)
    )

    converted = pd.to_numeric(normalized, errors="coerce")

    numeric_mask = converted.notna()
    numeric_count = int(numeric_mask.sum())
    total_count = len(values)
    numeric_ratio = numeric_count / total_count

    # Require at least 3 non-missing values and 80% numeric values.
    if total_count >= 3 and numeric_ratio >= 0.8:
        return {
            "numeric_count": numeric_count,
            "total_count": total_count,
            "numeric_percentage": round(numeric_ratio * 100, 2),
            "examples": text_values[numeric_mask].head(5).tolist()
        }

    return None


def profile_dataset(df: pd.DataFrame) -> dict:
    issues = []

    # 1. Detect missing values.
    for column in df.columns:
        missing_count = int(df[column].isna().sum())

        if missing_count > 0:
            issues.append({
                "type": "MISSING_VALUES",
                "severity": assess_severity(
                    missing_count, len(df)
                ),
                "column": str(column),
                "count": missing_count,
                "percentage": round(
                    missing_count / len(df) * 100, 2
                ) if len(df) else 0,
                "recommendation": (
                    "Inspect missing values and choose an "
                    "appropriate filling or removal strategy."
                )
            })

    # 2. Detect exact duplicate rows.
    duplicate_count = int(df.duplicated().sum())

    if duplicate_count > 0:
        issues.append({
            "type": "DUPLICATE_ROWS",
            "severity": assess_severity(
                duplicate_count, len(df)
            ),
            "column": None,
            "count": duplicate_count,
            "recommendation": (
                "Review duplicate rows before removing them."
            )
        })

    # 3. Detect possible numeric outliers using the IQR method.
    numeric_columns = df.select_dtypes(
        include="number"
    ).columns

    for column in numeric_columns:
        series = df[column].dropna()

        # Avoid unreliable outlier detection on small or
        # low-cardinality samples.
        if len(series) < 20 or series.nunique() < 10:
            continue

        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1

        if iqr == 0:
            continue

        lower_bound = q1 - 3 * iqr
        upper_bound = q3 + 3 * iqr

        outliers = series[
            (series < lower_bound) |
            (series > upper_bound)
        ]

        if not outliers.empty:
            issues.append({
                "type": "POSSIBLE_OUTLIERS",
                "severity": assess_severity(
                    len(outliers), len(series)
                ),
                "column": str(column),
                "count": int(len(outliers)),
                "examples": [
                    float(value)
                    for value in outliers.head(5).tolist()
                ],
                "recommendation": (
                    "Inspect unusual values. Do not remove them "
                    "without checking whether they are valid."
                )
            })

    # 4. Detect numbers stored as text and mixed-type columns.
    text_columns = df.select_dtypes(
        include=["object", "string"]
    ).columns

    for column in text_columns:
        values = df[column].dropna()

        if values.empty:
            continue

        # First, check whether this is mostly a numeric column
        # stored as text, such as "$10,000" or "1,250".
        numeric_text_result = detect_numeric_text(values)

        if numeric_text_result is not None:
            issues.append({
                "type": "NUMERIC_STORED_AS_TEXT",
                "severity": "medium",
                "column": str(column),
                "count": numeric_text_result["numeric_count"],
                "percentage": numeric_text_result[
                    "numeric_percentage"
                ],
                "examples": numeric_text_result["examples"],
                "recommendation": (
                    "This column appears to contain numeric values "
                    "stored as text. Review its meaning and convert "
                    "it to a numeric type if appropriate."
                )
            })

            # Avoid reporting the same column again as a
            # generic type mismatch.
            continue

        # Otherwise, check for plain numeric and non-numeric
        # values mixed in the same column.
        converted = pd.to_numeric(values, errors="coerce")
        numeric_mask = converted.notna()

        if numeric_mask.any() and (~numeric_mask).any():
            mismatch_count = int((~numeric_mask).sum())
            total_count = len(values)

            issues.append({
                "type": "POSSIBLE_TYPE_MISMATCH",
                "severity": assess_severity(
                    mismatch_count, total_count
                ),
                "column": str(column),
                "count": mismatch_count,
                "examples": [
                    str(value)
                    for value in values[~numeric_mask].head(5)
                ],
                "recommendation": (
                    "Inspect inconsistent values and determine "
                    "the intended column type before conversion."
                )
            })

    return {
        "rows": len(df),
        "columns_count": len(df.columns),
        "issues_count": len(issues),
        "issues": issues
    }
