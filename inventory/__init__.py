from __future__ import annotations

import logging
from pathlib import Path

from flask import Flask, render_template

from .routes import create_items_blueprint
from .storage import JSONLStorage


def create_app() -> Flask:
    base_dir = Path(__file__).resolve().parent.parent
    app = Flask(
        __name__,
        static_folder=str(base_dir / "static"),
        template_folder=str(base_dir / "templates"),
    )
    app.config.from_mapping(JSON_SORT_KEYS=False, JSONIFY_PRETTYPRINT_REGULAR=False)

    data_file = base_dir / "data" / "items.jsonl"
    storage = JSONLStorage(data_file)

    app.register_blueprint(create_items_blueprint(storage), url_prefix="/api/v1/items")

    @app.route("/")
    def dashboard():
        return render_template("index.html")

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    app.logger.setLevel(logging.INFO)

    return app
