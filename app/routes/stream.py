"""Server-Sent Events endpoint."""
from __future__ import annotations

from flask import Blueprint

from app.services.realtime import stream_response

stream_bp = Blueprint("stream", __name__)


@stream_bp.get("/stream")
def stream():
    return stream_response()
