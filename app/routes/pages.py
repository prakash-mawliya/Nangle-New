"""Server-rendered pages for shell + SEO."""
from __future__ import annotations

from pathlib import Path

from flask import Blueprint, current_app, render_template, send_from_directory

pages_bp = Blueprint("pages", __name__)


@pages_bp.get("/")
def home():
    return render_template("home.html", page="home")


@pages_bp.get("/info")
def info():
    return render_template("info.html", page="info")


@pages_bp.get("/news")
def news():
    return render_template("news.html", page="news")


@pages_bp.get("/gallery")
def gallery():
    return render_template("gallery.html", page="gallery")


@pages_bp.get("/about")
def about():
    return render_template("about.html", page="about")


@pages_bp.get("/service-worker.js")
def service_worker():
    root = Path(current_app.root_path).parent
    return send_from_directory(root, "service-worker.js")
