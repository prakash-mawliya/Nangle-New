"""Standard JSON response helpers."""
from __future__ import annotations

from typing import Any, Dict, Tuple

from flask import jsonify


def ok(payload: Dict[str, Any], message: str | None = None, status: int = 200) -> Tuple[Any, int]:
    body = {"status": "ok", "payload": payload}
    if message:
        body["message"] = message
    return jsonify(body), status


def error(message: str, status: int = 400, payload: Dict[str, Any] | None = None) -> Tuple[Any, int]:
    body = {"status": "error", "message": message}
    if payload:
        body["payload"] = payload
    return jsonify(body), status
