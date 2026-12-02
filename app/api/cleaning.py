
import re
from io import BytesIO

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from app.services.dataset_store import load_dataset
from app.services.cleaner import clean_dataset

router = APIRouter()


@router.post("/clean/download")
def download_cleaned_dataset(
    session_id: str,
    dataset_id: str,
    remove_duplicates: bool = False,
    fill_numeric_missing: bool = False,
    output_format: str = "csv",
    invalid_numeric_values: str = "keep",
):
    output_format = output_format.lower()

    if output_format not in {"csv", "xlsx"}:
        raise HTTPException(
            status_code=400,
            detail="Output format must be csv or xlsx.",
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

        output = BytesIO()

        if output_format == "csv":
            cleaned_df.to_csv(
                output,
                index=False,
                encoding="utf-8-sig",
            )
            media_type = "text/csv"
        else:
            cleaned_df.to_excel(
                output,
                index=False,
                engine="openpyxl",
            )
            media_type = (
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            )

        output.seek(0)

        base_name = re.sub(
            r"[^A-Za-z0-9_-]",
            "_",
            filename.rsplit(".", 1)[0],
        )
        download_name = f"cleaned_{base_name}.{output_format}"

        return StreamingResponse(
            output,
            media_type=media_type,
            headers={
                "Content-Disposition": (
                    f'attachment; filename="{download_name}"'
                ),
                "X-Dataset-ID": dataset_id,
                "X-Rows-Before": str(len(df)),
                "X-Rows-After": str(len(cleaned_df)),
                "X-Duplicates-Removed": str(
                    report["duplicate_rows_removed"]
                ),
            },
        )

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
            detail="Could not clean the dataset. Please try again.",
        ) from exc
