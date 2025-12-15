"""File handling helpers."""
from __future__ import annotations

import os
import secrets
from pathlib import Path
from typing import Optional

from flask import current_app
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename


def allowed_file(filename: str) -> bool:
    ext = filename.rsplit(".", 1)[-1].lower()
    return ext in current_app.config.get("ALLOWED_IMAGE_EXTENSIONS", set())


def save_upload(file: Optional[FileStorage]) -> Optional[str]:
    if not file or file.filename == "":
        return None
    if not allowed_file(file.filename):
        raise ValueError("Unsupported file type")

    upload_folder = Path(current_app.config["UPLOAD_FOLDER"]).resolve()
    upload_folder.mkdir(parents=True, exist_ok=True)

    ext = file.filename.rsplit(".", 1)[-1].lower()
    token = secrets.token_hex(8)
    filename = secure_filename(f"{token}.{ext}")
    destination = upload_folder / filename
    file.save(destination)
    relative = os.path.relpath(destination, Path(current_app.root_path).parent)
    return "/" + relative.replace(os.sep, "/")
