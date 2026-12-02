
from fastapi import APIRouter, File, Form, HTTPException, UploadFile


from app.services.dataset_store import save_dataset, load_dataset
from app.services.profiler import profile_dataset
from app.services.session_store import create_session

router = APIRouter()

SUPPORTED_EXTENSIONS = {"csv", "xlsx", "xls"}



@router.post("/upload")
async def upload_dataset(
    file: UploadFile = File(...),
    session_id: str | None = Form(None),
):
    if not session_id:
        session_id = create_session()

    filename = file.filename or ""

    if not filename or "." not in filename:
        raise HTTPException(
            status_code=400,
            detail="The uploaded filename is invalid.",
        )

    extension = filename.lower().rsplit(".", 1)[-1]

    if extension not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only CSV, XLSX, and XLS files are supported.",
        )

    try:
        content = await file.read()

        if not content:
            raise HTTPException(
                status_code=400,
                detail="The uploaded file is empty.",
            )

        dataset_id = save_dataset(
            content=content,
            filename=filename,
            session_id=session_id,
        )

        df, saved_filename = load_dataset(
            dataset_id=dataset_id,
            session_id=session_id,
        )

        profile = profile_dataset(df)

        return {
            "session_id": session_id,
            "dataset_id": dataset_id,
            "filename": saved_filename,
            "rows": len(df),
            "columns_count": len(df.columns),
            "columns": [str(column) for column in df.columns],
            "profile": profile,
            "message": "Dataset uploaded and profiled successfully.",
        }

    except HTTPException:
        raise

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Could not process the uploaded dataset.",
        ) from exc

    finally:
        await file.close()
