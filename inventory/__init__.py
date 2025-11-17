from flask import Flask, render_template
from .routes import api_bp
import os
import logging


def create_app():
    app = Flask(__name__, template_folder=os.path.join(os.path.dirname(__file__), 'templates'))

    # create data folder and ensure items file exists
    DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
    os.makedirs(DATA_DIR, exist_ok=True)
    items_file = os.path.join(DATA_DIR, "items.jsonl")
    if not os.path.exists(items_file):
        open(items_file, "a", encoding="utf-8").close()

    # Basic logging
    logging.basicConfig(level=logging.INFO)

    # Register blueprints
    app.register_blueprint(api_bp, url_prefix="/api/v1")

    # Root page for UI
    @app.route("/")
    def index():
        return render_template('index.html')

    return app
