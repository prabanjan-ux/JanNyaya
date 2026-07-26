from __future__ import annotations

import logging

from dotenv import load_dotenv
load_dotenv()

from flask import Flask, jsonify
from flask_cors import CORS

from routes import register_blueprints


def create_app() -> Flask:

    app = Flask(__name__)

    app.config["JSON_SORT_KEYS"] = False
    app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024

    # -------------------------------------------------------
    # CORS
    # -------------------------------------------------------

    CORS(
        app,
        resources={
            r"/*": {
                "origins": "*"
            }
        }
    )

    # -------------------------------------------------------
    # Logging
    # -------------------------------------------------------

    logging.basicConfig(
        level=logging.INFO,
        format=(
            "%(asctime)s | "
            "%(levelname)s | "
            "%(name)s | "
            "%(message)s"
        ),
    )

    logger = logging.getLogger(__name__)

    logger.info("Starting JanNyaya Backend...")

    # -------------------------------------------------------
    # Register Routes
    # -------------------------------------------------------

    register_blueprints(app)

    logger.info("Blueprints registered successfully.")

    # -------------------------------------------------------
    # Root Endpoint
    # -------------------------------------------------------

    @app.route("/", methods=["GET"])
    def home():

        return jsonify(
            {
                "application": "JanNyaya Backend",
                "version": "1.0.0",
                "status": "running",
            }
        )

    logger.info("Application started successfully.")

    return app


app = create_app()


if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True,
    )