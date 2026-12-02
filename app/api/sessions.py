
from fastapi import APIRouter, HTTPException

from app.services.session_store import (
    create_session,
    load_session,
    delete_session,
)

router = APIRouter()


@router.post("/session")
def start_session():
    try:
        session_id = create_session()

        return {
            "session_id": session_id,
            "message": "Session created successfully.",
        }

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Could not create session.",
        ) from exc


@router.get("/session/{session_id}")
def get_session(session_id: str):
    try:
        session = load_session(session_id)

        return {
            "session_id": session["session_id"],
            "dataset_count": len(session["dataset_ids"]),
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc


@router.post("/session/end")
def end_session(session_id: str):
    try:
        return delete_session(session_id)

    except ValueError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Could not completely delete the session data.",
        ) from exc
