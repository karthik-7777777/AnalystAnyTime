
import json
import uuid
from io import BytesIO
from pathlib import Path

import pandas as pd

from app.services.session_store import (
    load_session,
    add_dataset_to_session,
)

UPLOAD_DIR = Path(__file__).resolve().parents[1] / "data" / "uploads"

SUPPORTED_EXTENSIONS = {"csv", "xlsx", "xls"}


def _validate_dataset_id(dataset_id: str) -> None:
    if (
        not isinstance(dataset_id, str)
        or len(dataset_id) != 32
        or any(c not in "0123456789abcdef" for c in dataset_id)
    ):
        raise ValueError("Invalid dataset ID.")


def save_dataset(content: bytes, filename: str, session_id: str) -> str:
    """Save a dataset and register it to an existing session."""
    load_session(session_id)

    if not filename or "." not in filename:
        raise ValueError("The uploaded filename is invalid.")

    extension = filename.lower().rsplit(".", 1)[-1]

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            "Unsupported file extension. Use CSV, XLSX, or XLS."
        )

    if not content:
        raise ValueError("The uploaded file is empty.")

    # Validate that the file can be parsed before storing it.
    try:
        if extension == "csv":
            pd.read_csv(BytesIO(content), nrows=5)
        else:
            pd.read_excel(BytesIO(content), nrows=5)
    except Exception as exc:
        raise ValueError(
            "The uploaded file is invalid or cannot be read."
        ) from exc

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    dataset_id = uuid.uuid4().hex
    stored_filename = f"{dataset_id}.{extension}"
    data_path = UPLOAD_DIR / stored_filename
    metadata_path = UPLOAD_DIR / f"{dataset_id}.json"

    metadata = {
        "dataset_id": dataset_id,
        "session_id": session_id,
        "filename": Path(filename).name,
        "extension": extension,
        "stored_filename": stored_filename,
    }

    try:
        data_path.write_bytes(content)
        metadata_path.write_text(
            json.dumps(metadata),
            encoding="utf-8",
        )
        add_dataset_to_session(session_id, dataset_id)
    except Exception:
        data_path.unlink(missing_ok=True)
        metadata_path.unlink(missing_ok=True)
        raise

    return dataset_id


def load_dataset(
    dataset_id: str,
    session_id: str,
) -> tuple[pd.DataFrame, str]:
    """Load a dataset only when it belongs to the supplied session."""
    session = load_session(session_id)
    _validate_dataset_id(dataset_id)

    # Check the session registry as well as the dataset metadata.
    if dataset_id not in session["dataset_ids"]:
        raise ValueError("This dataset does not belong to the session.")

    metadata_path = UPLOAD_DIR / f"{dataset_id}.json"

    if not metadata_path.is_file():
        raise ValueError("Dataset not found or expired. Please upload it again.")

    try:
        metadata = json.loads(
            metadata_path.read_text(encoding="utf-8")
        )
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError("Dataset metadata is invalid.") from exc

    if (
        not isinstance(metadata, dict)
        or metadata.get("dataset_id") != dataset_id
        or metadata.get("session_id") != session_id
    ):
        raise ValueError("Dataset ownership validation failed.")

    extension = metadata.get("extension")

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError("The stored dataset format is unsupported.")

    expected_filename = f"{dataset_id}.{extension}"

    if metadata.get("stored_filename") != expected_filename:
        raise ValueError("Invalid stored dataset filename.")

    data_path = UPLOAD_DIR / expected_filename

    try:
        content = data_path.read_bytes()
    except OSError as exc:
        raise ValueError("Stored dataset is missing or unavailable.") from exc

    try:
        if extension == "csv":
            df = pd.read_csv(BytesIO(content))
        else:
            df = pd.read_excel(BytesIO(content))
    except Exception as exc:
        raise ValueError("Could not read the stored dataset.") from exc

    # Touch metadata so the dataset also records its last access.
    metadata_path.touch()

    return df, metadata["filename"]
