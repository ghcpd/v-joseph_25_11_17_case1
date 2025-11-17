"""Flask application factory for the inventory service."""

from __future__ import annotations

import logging
from pathlib import Path

from flask import Flask, jsonify, render_template


def create_app() -> Flask:
    app = Flask(
        __name__,
        static_folder=str(Path(__file__).resolve().parent / "static"),
        template_folder=str(Path(__file__).resolve().parent / "templates"),
    )
    app.config.setdefault("JSON_SORT_KEYS", False)
    _configure_logging(app)

    from .routes import api_bp

    app.register_blueprint(api_bp, url_prefix="/api/v1")

    @app.get("/")
    def dashboard():
        return render_template("index.html")

    @app.get("/health")
    def health():
        return jsonify({"service": "inventory-api", "status": "ok"})

    return app


def _configure_logging(app: Flask) -> None:
    if not logging.getLogger().handlers:
        logging.basicConfig(level=logging.INFO)
    app.logger.setLevel(logging.INFO)
