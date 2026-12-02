
import json
import time
import uuid
from pathlib import Path

SESSION_DIR = Path(__file__).resolve().parents[1] / "data" / "sessions"
EXPIRY_SECONDS = 60 * 60


def _validate_session_id(session_id: str) -> None:
    if (
        not isinstance(session_id, str)
        or len(session_id) != 32
        or any(c not in "0123456789abcdef" for c in session_id)
    ):
        raise ValueError("Invalid session ID.")


def _read_session(session_id: str) -> tuple[dict, Path]:
    _validate_session_id(session_id)
    path = SESSION_DIR / f"{session_id}.json"

    if not path.is_file():
        raise ValueError("Session not found or expired.")

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError("Session data is invalid.") from exc

    if (
        not isinstance(data, dict)
        or data.get("session_id") != session_id
        or not isinstance(data.get("dataset_ids"), list)
    ):
        raise ValueError("Session data is invalid.")

    return data, path


def create_session() -> str:
    SESSION_DIR.mkdir(parents=True, exist_ok=True)
    cleanup_expired_sessions()

    session_id = uuid.uuid4().hex
    session_data = {
        "session_id": session_id,
        "dataset_ids": [],
    }

    path = SESSION_DIR / f"{session_id}.json"
    path.write_text(json.dumps(session_data), encoding="utf-8")

    return session_id


def load_session(session_id: str) -> dict:
    """Load a session, rejecting and deleting expired sessions."""
    data, path = _read_session(session_id)

    if time.time() - path.stat().st_mtime > EXPIRY_SECONDS:
        try:
            delete_session(session_id)
        except (ValueError, RuntimeError, OSError):
            pass
        raise ValueError("Session not found or expired.")

    # Refresh inactivity only after confirming the session is valid.
    path.touch()
    return data


def add_dataset_to_session(session_id: str, dataset_id: str) -> None:
    data = load_session(session_id)

    if dataset_id not in data["dataset_ids"]:
        data["dataset_ids"].append(dataset_id)

    path = SESSION_DIR / f"{session_id}.json"
    temporary_path = path.with_suffix(".tmp")

    temporary_path.write_text(
        json.dumps(data),
        encoding="utf-8",
    )
    temporary_path.replace(path)


def delete_session(session_id: str) -> dict:
    """Delete a session and every dataset registered to it."""
    from app.services.dataset_store import UPLOAD_DIR

    data, session_path = _read_session(session_id)
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    deleted_datasets = 0
    failures = []

    for dataset_id in data["dataset_ids"]:
        if (
            not isinstance(dataset_id, str)
            or len(dataset_id) != 32
            or any(c not in "0123456789abcdef" for c in dataset_id)
        ):
            failures.append("Invalid dataset reference.")
            continue

        metadata_path = UPLOAD_DIR / f"{dataset_id}.json"

        # Already deleted: nothing remains to remove.
        if not metadata_path.exists():
            continue

        try:
            metadata = json.loads(
                metadata_path.read_text(encoding="utf-8")
            )

            extension = metadata.get("extension")
            expected_filename = f"{dataset_id}.{extension}"

            if (
                metadata.get("dataset_id") != dataset_id
                or metadata.get("session_id") != session_id
                or extension not in {"csv", "xlsx", "xls"}
                or metadata.get("stored_filename") != expected_filename
            ):
                failures.append("Dataset metadata validation failed.")
                continue

            data_path = UPLOAD_DIR / expected_filename
            data_path.unlink(missing_ok=True)
            metadata_path.unlink(missing_ok=True)
            deleted_datasets += 1

        except (OSError, ValueError, KeyError, TypeError):
            failures.append("A dataset could not be deleted.")

    # Keep the session record if cleanup was incomplete so it can be retried.
    if failures:
        raise RuntimeError(
            f"Session cleanup was incomplete ({len(failures)} failure(s))."
        )

    session_path.unlink(missing_ok=True)

    return {
        "session_id": session_id,
        "deleted_datasets": deleted_datasets,
        "message": "Session ended and its stored datasets were deleted.",
    }


def cleanup_expired_sessions() -> None:
    SESSION_DIR.mkdir(parents=True, exist_ok=True)
    now = time.time()

    for path in SESSION_DIR.glob("*.json"):
        try:
            if now - path.stat().st_mtime <= EXPIRY_SECONDS:
                continue

            session_id = path.stem
            data, _ = _read_session(session_id)

            if data["session_id"] == session_id:
                delete_session(session_id)

        except (OSError, ValueError, RuntimeError, TypeError):
            # Retain records when cleanup cannot be completed safely.
            continue
