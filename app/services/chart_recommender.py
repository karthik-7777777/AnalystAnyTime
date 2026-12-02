
from datetime import date, datetime


def is_numeric(value) -> bool:
    """Return True for numeric values, excluding booleans."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def is_date_value(value) -> bool:
    """Recognize Python dates and common date strings."""

    if isinstance(value, (date, datetime)):
        return True

    if not isinstance(value, str):
        return False

    value = value.strip()

    if not value:
        return False

    formats = (
        "%Y-%m-%d",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%dT%H:%M:%S",
        "%d-%m-%Y",
        "%d/%m/%Y",
        "%m/%d/%Y",
    )

    for fmt in formats:
        try:
            datetime.strptime(value, fmt)
            return True
        except ValueError:
            continue

    return False


def unavailable_chart(reason: str) -> dict:
    """Return a consistent response when a chart is unsuitable."""

    return {
        "available": False,
        "type": None,
        "title": None,
        "x_axis": None,
        "y_axis": None,
        "reason": reason,
    }


def recommend_chart(question: str, analysis: dict) -> dict:
    """
    Recommend a chart from the user's question and SQL results.

    This function uses rules only. It does not call an LLM
    or modify the query results.
    """

    columns = analysis.get("columns", [])
    rows = analysis.get("rows", [])

    if not columns or not rows:
        return unavailable_chart(
            "No result data is available for visualization."
        )

    question_lower = question.lower()

    # 1. Detect the chart type requested by the user.
    requested_type = None

    if any(word in question_lower for word in (
        "pie chart", "pie graph", "donut chart", "doughnut chart"
    )):
        requested_type = "pie"

    elif any(word in question_lower for word in (
        "line chart", "line graph"
    )):
        requested_type = "line"

    elif any(word in question_lower for word in (
        "bar chart", "bar graph"
    )):
        requested_type = "bar"

    elif any(word in question_lower for word in (
        "scatter plot", "scatter chart"
    )):
        requested_type = "scatter"

    # 2. Identify numeric, categorical and date columns.
    numeric_columns = []
    categorical_columns = []
    date_columns = []

    for column in columns:
        values = [
            row.get(column)
            for row in rows
            if row.get(column) is not None
        ]

        if not values:
            continue

        if all(is_numeric(value) for value in values):
            numeric_columns.append(column)

        elif all(is_date_value(value) for value in values):
            date_columns.append(column)

        else:
            categorical_columns.append(column)

    # 3. Determine the preferred numeric column.
    percentage_words = (
        "percentage",
        "percent",
        "share",
        "proportion",
    )

    count_words = (
        "call count",
        "number of calls",
        "volume",
    )

    asks_percentage = any(
        word in question_lower for word in percentage_words
    )

    asks_count = any(
        word in question_lower for word in count_words
    )

    if asks_percentage:
        y_column = next(
            (
                column
                for column in numeric_columns
                if any(
                    word in column.lower()
                    for word in (
                        "percentage",
                        "percent",
                        "share",
                        "ratio",
                    )
                )
            ),
            numeric_columns[0] if numeric_columns else None,
        )

    elif asks_count:
        y_column = next(
            (
                column
                for column in numeric_columns
                if "count" in column.lower()
            ),
            numeric_columns[0] if numeric_columns else None,
        )

    else:
        y_column = numeric_columns[0] if numeric_columns else None

    # 4. Handle date + numeric results.
    if date_columns and numeric_columns:
        if requested_type == "scatter":
            if len(numeric_columns) >= 2:
                return {
                    "available": True,
                    "type": "scatter",
                    "title": (
                        f"{numeric_columns[1]} vs {numeric_columns[0]}"
                    ),
                    "x_axis": numeric_columns[0],
                    "y_axis": numeric_columns[1],
                    "reason": (
                        "Two numeric columns are available "
                        "for a scatter plot."
                    ),
                }

            return unavailable_chart(
                "A scatter plot requires two numeric columns."
            )

        chart_type = requested_type or "line"

        return {
            "available": True,
            "type": chart_type,
            "title": f"{y_column} over {date_columns[0]}",
            "x_axis": date_columns[0],
            "y_axis": y_column,
            "reason": (
                "The results contain a date column "
                "and a numeric column."
            ),
        }

    # 5. Handle category + numeric results.
    if categorical_columns and numeric_columns:
        x_column = categorical_columns[0]

        if requested_type == "scatter":
            if len(numeric_columns) >= 2:
                return {
                    "available": True,
                    "type": "scatter",
                    "title": (
                        f"{numeric_columns[1]} vs {numeric_columns[0]}"
                    ),
                    "x_axis": numeric_columns[0],
                    "y_axis": numeric_columns[1],
                    "reason": (
                        "Two numeric columns are available "
                        "for a scatter plot."
                    ),
                }

            return unavailable_chart(
                "A scatter plot requires two numeric columns."
            )

        # Prefer a pie chart for percentage/share questions
        # unless the user explicitly requested another chart.
        if requested_type is not None:
            chart_type = requested_type

        elif asks_percentage:
            chart_type = "pie"

        elif any(word in question_lower for word in (
            "trend",
            "over time",
            "over the years",
        )):
            chart_type = "line"

        else:
            chart_type = "bar"

        return {
            "available": True,
            "type": chart_type,
            "title": f"{y_column} by {x_column}",
            "x_axis": x_column,
            "y_axis": y_column,
            "reason": (
                "The results contain a categorical column "
                "and a numeric column."
            ),
        }

    # 6. Handle scatter plots with two numeric columns
    # even when no categorical column exists.
    if requested_type == "scatter" and len(numeric_columns) >= 2:
        return {
            "available": True,
            "type": "scatter",
            "title": f"{numeric_columns[1]} vs {numeric_columns[0]}",
            "x_axis": numeric_columns[0],
            "y_axis": numeric_columns[1],
            "reason": (
                "Two numeric columns are available "
                "for a scatter plot."
            ),
        }

    return unavailable_chart(
        "The query results do not contain suitable columns "
        "for a supported chart."
    )
