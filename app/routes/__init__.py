"""Blueprint registration helper."""
from __future__ import annotations

from flask import Flask

from .api import api_bp
from .pages import pages_bp
from .stream import stream_bp


def register_blueprints(app: Flask) -> None:
    app.register_blueprint(pages_bp)
    app.register_blueprint(api_bp)
    app.register_blueprint(stream_bp)
