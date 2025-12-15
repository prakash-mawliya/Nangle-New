"""Application extension singletons for Digital Nangle portal."""
from __future__ import annotations

import os
from typing import Optional

from flask import Flask
from flask_cors import CORS
from flask_socketio import SocketIO
from pymongo import MongoClient

# SocketIO async mode configurable so we can avoid eventlet when unavailable.
_async_mode = os.getenv("SOCKETIO_ASYNC_MODE", "threading")
socketio = SocketIO(async_mode=_async_mode, cors_allowed_origins="*")

# CORS helper applied to API + realtime endpoints.
cors = CORS()

_mongo_client: Optional[MongoClient] = None
_db_name: Optional[str] = None


def init_mongo(app: Flask) -> None:
    """Initialize a shared Mongo client and attach db handle to the app."""
    global _mongo_client, _db_name

    if _mongo_client is not None:
        return

    uri = app.config.get("MONGODB_URI")
    if not uri:
        raise RuntimeError("MONGODB_URI is not configured")

    _db_name = app.config.get("MONGODB_DB")
    if not _db_name:
        raise RuntimeError("MONGODB_DB is not configured")

    _mongo_client = MongoClient(uri, retryWrites=True, connectTimeoutMS=5000)
    app.mongo_client = _mongo_client
    app.mongo_db = _mongo_client[_db_name]


def get_db(app: Optional[Flask] = None):
    """Return the current Mongo database handle."""
    ctx_app = app
    if ctx_app is None:
        from flask import current_app

        ctx_app = current_app

    db = getattr(ctx_app, "mongo_db", None)
    if db is None:
        raise RuntimeError("MongoDB client has not been initialized yet")
    return db
