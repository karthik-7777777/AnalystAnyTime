
from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel, Field

from app.services.dataset_store import load_dataset
from app.services.analyzer import analyze_dataframe
from app.services.sql_generator import generate_sql
from app.services.sql_executor import execute_sql
from app.services.result_explainer import generate_explanation
from app.services.chart_recommender import recommend_chart
from app.services.chart_renderer import render_chart


router = APIRouter()


class AskAnalysisRequest(BaseModel):
    session_id: str
    dataset_id: str
    question: str = Field(min_length=3, max_length=1000)


@router.post("/analysis")
def analyze_dataset(
    session_id: str,
    dataset_id: str,
    operation: str = "summary",
    column: str | None = None,
    group_by: str | None = None,
    aggregation: str = "sum",
    limit: int = 10,
):
    """Perform a predefined analysis on the uploaded dataset."""

    try:
        df, filename = load_dataset(
            dataset_id=dataset_id,
            session_id=session_id,
        )

        result = analyze_dataframe(
            df=df,
            operation=operation,
            column=column,
            group_by=group_by,
            aggregation=aggregation,
            limit=limit,
        )

        return {
            "session_id": session_id,
            "dataset_id": dataset_id,
            "filename": filename,
            "analysis": result,
        }

    except ValueError as exc:
        message = str(exc)

        status_code = (
            404
            if (
                "not found" in message.lower()
                or "expired" in message.lower()
            )
            else 400
        )

        raise HTTPException(
            status_code=status_code,
            detail=message,
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Analysis failed. Please try again.",
        ) from exc


@router.post("/analysis/ask")
def ask_analysis(request: AskAnalysisRequest):
    """
    Answer a natural-language question using generated SQL,
    explain the results, and recommend a suitable chart.
    """

    # 1. Load the dataset and verify session ownership.
    try:
        df, filename = load_dataset(
            dataset_id=request.dataset_id,
            session_id=request.session_id,
        )

    except ValueError as exc:
        message = str(exc)
        message_lower = message.lower()

        status_code = (
            404
            if (
                "not found" in message_lower
                or "expired" in message_lower
                or "does not belong" in message_lower
            )
            else 400
        )

        raise HTTPException(
            status_code=status_code,
            detail=message,
        ) from exc

    # 2. Generate SQL and execute it.
    try:
        sql = generate_sql(request.question, df)
        result = execute_sql(sql, df)

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=(
                "Could not answer this question with a valid query. "
                "Try rephrasing it using the available dataset columns."
            ),
        ) from exc

    except RuntimeError as exc:
        raise HTTPException(
            status_code=500,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=(
                "AI analysis failed. Check your Groq configuration "
                "and try again."
            ),
        ) from exc

    # 3. Generate an explanation of the actual results.
    try:
        explanation = generate_explanation(
            question=request.question,
            sql=sql,
            analysis=result,
        )
        explanation_status = "success"

    except Exception:
        explanation = (
            "The query executed successfully, but an AI explanation "
            "could not be generated. Please refer to the results."
        )
        explanation_status = "unavailable"

    # 4. Recommend a chart.
    try:
        visualization = recommend_chart(
            question=request.question,
            analysis=result,
        )

    except Exception:
        visualization = {
            "available": False,
            "type": None,
            "title": None,
            "x_axis": None,
            "y_axis": None,
            "reason": "Chart recommendation could not be generated.",
        }

    # 5. Return the analysis, explanation, and chart recommendation.
    return {
        "session_id": request.session_id,
        "dataset_id": request.dataset_id,
        "filename": filename,
        "question": request.question,
        "sql": sql,
        "analysis": result,
        "explanation": explanation,
        "explanation_status": explanation_status,
        "visualization": visualization,
    }


@router.post("/analysis/ask/chart")
def ask_analysis_with_chart(request: AskAnalysisRequest):
    """
    Execute a natural-language analysis and return
    the generated chart as a PNG image.
    """

    # 1. Load the dataset and verify session ownership.
    try:
        df, filename = load_dataset(
            dataset_id=request.dataset_id,
            session_id=request.session_id,
        )

    except ValueError as exc:
        message = str(exc)
        message_lower = message.lower()

        status_code = (
            404
            if (
                "not found" in message_lower
                or "expired" in message_lower
                or "does not belong" in message_lower
            )
            else 400
        )

        raise HTTPException(
            status_code=status_code,
            detail=message,
        ) from exc

    # 2. Generate and execute SQL.
    try:
        sql = generate_sql(request.question, df)
        result = execute_sql(sql, df)

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=(
                "Could not answer this question with a valid query. "
                "Try rephrasing it using the available dataset columns."
            ),
        ) from exc

    except RuntimeError as exc:
        raise HTTPException(
            status_code=500,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="AI analysis failed. Please try again.",
        ) from exc

    # 3. Recommend a suitable chart.
    try:
        visualization = recommend_chart(
            question=request.question,
            analysis=result,
        )

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Could not recommend a chart.",
        ) from exc

    if not visualization.get("available"):
        raise HTTPException(
            status_code=422,
            detail=visualization.get(
                "reason",
                "No suitable chart is available for these results.",
            ),
        )

    # 4. Render the actual chart image.
    try:
        image_bytes = render_chart(
            visualization=visualization,
            analysis=result,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Could not generate the chart image.",
        ) from exc

    # 5. Return the PNG image.
    return Response(
        content=image_bytes,
        media_type="image/png",
        headers={
            "Content-Disposition": 'inline; filename="analysis_chart.png"'
        },
    )
