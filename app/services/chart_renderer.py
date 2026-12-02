
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from io import BytesIO


def render_chart(visualization: dict, analysis: dict) -> bytes:
    """Generate a PNG chart from SQL query results."""

    chart_type = visualization.get("type")
    x_column = visualization.get("x_axis")
    y_column = visualization.get("y_axis")
    rows = analysis.get("rows", [])

    if not visualization.get("available") or not rows:
        raise ValueError("No suitable data is available for a chart.")

    labels = [str(row.get(x_column)) for row in rows]
    values = [row.get(y_column) for row in rows]

    if not labels or not values or any(v is None for v in values):
        raise ValueError("The chart data is incomplete.")

    fig, ax = plt.subplots(figsize=(10, 6))

    if chart_type == "bar":
        ax.bar(labels, values)
        ax.set_xlabel(x_column)
        ax.set_ylabel(y_column)
        ax.tick_params(axis="x", labelrotation=45)

    elif chart_type == "line":
        ax.plot(labels, values, marker="o")
        ax.set_xlabel(x_column)
        ax.set_ylabel(y_column)
        ax.tick_params(axis="x", labelrotation=45)

    elif chart_type == "pie":
        ax.pie(values, labels=labels, autopct="%1.1f%%")
        ax.axis("equal")

    elif chart_type == "scatter":
        ax.scatter(labels, values)
        ax.set_xlabel(x_column)
        ax.set_ylabel(y_column)

    else:
        plt.close(fig)
        raise ValueError(f"Unsupported chart type: {chart_type}")

    ax.set_title(visualization.get("title") or "Analysis Chart")

    if chart_type != "pie":
        fig.tight_layout()

    image_buffer = BytesIO()
    fig.savefig(image_buffer, format="png", dpi=120, bbox_inches="tight")
    plt.close(fig)

    image_buffer.seek(0)
    return image_buffer.getvalue()
