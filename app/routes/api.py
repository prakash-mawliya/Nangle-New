"""REST API endpoints for Digital Nangle."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Dict

from flask import Blueprint, current_app, request
from pymongo import DESCENDING

from app.extensions import get_db
from app.services.ai import auto_tag_from_text, summarize_text
from app.services.realtime import emit_realtime
from app.utils.files import save_upload
from app.utils.responses import error, ok

api_bp = Blueprint("api", __name__, url_prefix="/api/v1")


# --------- helpers ---------

def _serialize(doc: Dict[str, Any]) -> Dict[str, Any]:
    doc = dict(doc)
    doc["id"] = str(doc.pop("_id"))
    if "date" in doc and isinstance(doc["date"], datetime):
        doc["date"] = doc["date"].isoformat()
    return doc


def _parse_since(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        if value.endswith("Z"):
            value = value.replace("Z", "+00:00")
        return datetime.fromisoformat(value)
    except ValueError:
        return None


# --------- news ---------


@api_bp.get("/news")
def get_news():
    limit = min(int(request.args.get("limit", 10)), 50)
    since = _parse_since(request.args.get("since"))
    before = _parse_since(request.args.get("before"))

    query: Dict[str, Any] = {}
    date_filters: Dict[str, Any] = {}
    if since:
        date_filters["$gt"] = since
    if before:
        date_filters["$lt"] = before
    if date_filters:
        query["date"] = date_filters

    db = get_db()
    cursor = db.news.find(query).sort("date", DESCENDING).limit(limit)
    news_items = [_serialize(doc) for doc in cursor]
    return ok({"news": news_items})


@api_bp.post("/news")
def post_news():
    data = request.form
    required = ["title", "content", "author"]
    if not all(data.get(field) for field in required):
        return error("Missing required fields", 422)

    image_url = None
    if "image" in request.files:
        try:
            image_url = save_upload(request.files["image"])
        except ValueError as exc:
            return error(str(exc), 415)

    payload = {
        "title": data.get("title").strip(),
        "content": data.get("content").strip(),
        "author": data.get("author").strip(),
        "lang": data.get("lang", "en"),
        "date": datetime.utcnow(),
        "likes": 0,
        "image_url": image_url,
    }

    if current_app.config.get("ENABLE_AI_SUMMARY"):
        payload["summary"] = summarize_text(payload["content"])
    else:
        payload["summary"] = payload["content"][:160]

    payload["tags"] = auto_tag_from_text(payload["content"])

    db = get_db()
    result = db.news.insert_one(payload)
    payload["_id"] = result.inserted_id

    serialized = _serialize(payload)
    emit_realtime("news_added", serialized)
    return ok({"news": serialized}, status=201)


# --------- businesses ---------


@api_bp.get("/businesses")
def get_businesses():
    category = request.args.get("category")
    query = {}
    if category:
        query["category"] = category
    search = request.args.get("q")
    if search:
        query["$text"] = {"$search": search}

    db = get_db()
    cursor = db.businesses.find(query).sort("name", 1)
    items = [_serialize(doc) for doc in cursor]
    return ok({"businesses": items})


@api_bp.post("/businesses")
def post_business():
    data = request.form
    required = ["name", "owner", "contact", "category"]
    if not all(data.get(field) for field in required):
        return error("Missing required fields", 422)

    phone = data.get("contact", "")
    if len(phone) < 6:
        return error("Invalid contact number", 422)

    image_url = None
    if "image" in request.files:
        try:
            image_url = save_upload(request.files["image"])
        except ValueError as exc:
            return error(str(exc), 415)

    payload = {
        "name": data.get("name").strip(),
        "owner": data.get("owner").strip(),
        "contact": phone.strip(),
        "open": data.get("open"),
        "close": data.get("close"),
        "category": data.get("category"),
        "address": data.get("address"),
        "date": datetime.utcnow(),
        "image_url": image_url,
    }

    db = get_db()
    result = db.businesses.insert_one(payload)
    payload["_id"] = result.inserted_id
    serialized = _serialize(payload)
    emit_realtime("business_added", serialized)
    return ok({"business": serialized}, status=201)


# --------- gallery ---------


@api_bp.get("/gallery")
def get_gallery():
    since = _parse_since(request.args.get("since"))
    query = {}
    if since:
        query["date"] = {"$gt": since}

    db = get_db()
    cursor = db.gallery.find(query).sort("date", DESCENDING)
    items = [_serialize(doc) for doc in cursor]
    return ok({"gallery": items})


@api_bp.post("/gallery")
def post_gallery():
    data = request.form
    if not data.get("uploader"):
        return error("Uploader is required", 422)
    if "image" not in request.files:
        return error("Image is required", 422)

    try:
        image_url = save_upload(request.files["image"])
    except ValueError as exc:
        return error(str(exc), 415)

    payload = {
        "uploader": data.get("uploader").strip(),
        "caption": data.get("caption", "").strip(),
        "date": datetime.utcnow(),
        "image_url": image_url,
        "tags": auto_tag_from_text(data.get("caption", "")),
    }

    db = get_db()
    result = db.gallery.insert_one(payload)
    payload["_id"] = result.inserted_id
    serialized = _serialize(payload)
    emit_realtime("photo_added", serialized)
    return ok({"photo": serialized}, status=201)
