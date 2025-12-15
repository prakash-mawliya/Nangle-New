"""Configuration objects for Digital Nangle portal."""
from __future__ import annotations

import os
from pathlib import Path
from typing import Type

BASE_DIR = Path(__file__).resolve().parent.parent


class BaseConfig:
    SECRET_KEY = os.getenv("SECRET_KEY", "change-me")
    JSON_SORT_KEYS = False
    MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
    MONGODB_DB = os.getenv("MONGODB_DB", "digital_nangle")
    UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", str(BASE_DIR / "static" / "uploads"))
    MAX_CONTENT_LENGTH = 20 * 1024 * 1024  # 20 MB uploads
    ENABLE_AI_SUMMARY = os.getenv("ENABLE_AI_SUMMARY", "1") == "1"
    ENABLE_IMAGE_MODERATION = os.getenv("ENABLE_IMAGE_MODERATION", "0") == "1"
    NEWS_SUMMARY_WORDS = int(os.getenv("NEWS_SUMMARY_WORDS", "60"))
    SOCKETIO_MESSAGE_QUEUE = os.getenv("SOCKETIO_MESSAGE_QUEUE")
    ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "gif"}
    SENTRY_DSN = os.getenv("SENTRY_DSN", "")


class DevelopmentConfig(BaseConfig):
    DEBUG = True


class ProductionConfig(BaseConfig):
    DEBUG = False
    SESSION_COOKIE_SECURE = True
    PREFERRED_URL_SCHEME = "https"


config_map = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}


def get_config(name: str | None = None) -> Type[BaseConfig]:
    if not name:
        name = os.getenv("FLASK_ENV", "development").lower()
    return config_map.get(name, DevelopmentConfig)
