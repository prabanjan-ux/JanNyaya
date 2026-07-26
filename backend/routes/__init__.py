from __future__ import annotations

from flask import Flask

from .upload import upload_bp
from .query import query_bp
from .health import health_bp
from .translator import translate_bp


def register_blueprints(app: Flask) -> None:

    app.register_blueprint(upload_bp)
    app.register_blueprint(query_bp)
    app.register_blueprint(health_bp)
    app.register_blueprint(translate_bp)