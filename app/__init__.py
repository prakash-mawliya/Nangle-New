"""Flask application factory for Digital Nangle."""
from __future__ import annotations

import logging
from pathlib import Path

from flask import Flask
from flask.cli import with_appcontext

from .config import BASE_DIR, get_config
from .extensions import cors, init_mongo, socketio
from .routes import register_blueprints


def create_app(config_name: str | None = None) -> Flask:
    app = Flask(
        __name__,
        static_folder=str(BASE_DIR / "static"),
        template_folder=str(BASE_DIR / "templates"),
    )
    config_cls = get_config(config_name)
    app.config.from_object(config_cls)
    app.config.from_prefixed_env()

    cors.init_app(app, resources={r"/api/*": {"origins": "*"}, r"/stream": {"origins": "*"}})
    init_mongo(app)
    socketio.init_app(app, message_queue=app.config.get("SOCKETIO_MESSAGE_QUEUE"))

    register_blueprints(app)
    register_cli(app)

    Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)

    if app.config.get("SENTRY_DSN"):
        _configure_sentry(app)

    return app


def register_cli(app: Flask) -> None:
    @app.cli.command("seed")
    @with_appcontext
    def seed_command() -> None:
        """Populate the database with starter content."""
        from app.extensions import get_db

        db = get_db()
        if db.news.count_documents({}) == 0:
            db.news.insert_many(
                [
                    {
                        "title": "स्वागत है — Digital Nangle",
                        "content": "पोर्टल अब लाइव है। गांव की खबरें realtime में पाएं।",
                        "author": "Digital Admin",
                        "lang": "hi",
                        "summary": "पोर्टल अब लाइव है।",
                        "tags": ["launch"],
                        "likes": 3,
                        "date": __import__("datetime").datetime.utcnow(),
                    }
                ]
            )
        app.logger.info("Seed data inserted (if needed)")


def _configure_sentry(app: Flask) -> None:
    try:
        import sentry_sdk  # type: ignore[import-not-found]
        from sentry_sdk.integrations.flask import FlaskIntegration  # type: ignore[import-not-found]
    except ImportError:
        app.logger.warning("Sentry SDK not installed; skipping monitoring setup")
        return

    sentry_sdk.init(
        dsn=app.config["SENTRY_DSN"],
        integrations=[FlaskIntegration()],
        traces_sample_rate=0.2,
        send_default_pii=False,
    )
    logging.getLogger("sentry_sdk").setLevel(logging.WARNING)
