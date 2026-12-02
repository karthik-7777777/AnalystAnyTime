
import json

from fastapi import APIRouter, HTTPException

from app.services.dataset_store import load_dataset
from app.services.cleaner import clean_dataset

router = APIRouter()


@router.post("/clean/preview")
def preview_cleaned_dataset(
    session_id: str,
    dataset_id: str,
    remove_duplicates: bool = False,
    fill_numeric_missing: bool = False,
    invalid_numeric_values: str = "keep",
    preview_rows: int = 10,
):
    if not 1 <= preview_rows <= 100:
        raise HTTPException(
            status_code=400,
            detail="preview_rows must be between 1 and 100.",
        )

    try:
        df, filename = load_dataset(
            dataset_id=dataset_id,
            session_id=session_id,
        )

        cleaned_df, report = clean_dataset(
            df,
            remove_duplicates=remove_duplicates,
            fill_numeric_missing=fill_numeric_missing,
            invalid_numeric_values=invalid_numeric_values,
        )

        # Convert values into JSON-compatible Python types.
        preview = json.loads(
            cleaned_df.head(preview_rows).to_json(
                orient="records",
                date_format="iso",
            )
        )

        return {
            "session_id": session_id,
            "dataset_id": dataset_id,
            "filename": filename,
            "rows_before": len(df),
            "rows_after": len(cleaned_df),
            "columns": [str(column) for column in cleaned_df.columns],
            "preview_rows": len(preview),
            "preview": preview,
            "cleaning_report": report,
            "message": (
                "Cleaning preview generated. "
                "The stored dataset was not modified."
            ),
        }

    except ValueError as exc:
        message = str(exc)
        status_code = (
            404
            if "not found" in message.lower()
            or "expired" in message.lower()
            else 400
        )
        raise HTTPException(
            status_code=status_code,
            detail=message,
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Could not generate the cleaning preview.",
        ) from exc
