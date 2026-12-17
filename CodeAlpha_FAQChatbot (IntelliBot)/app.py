"""Main Flask application entry point for IntelliBot."""

from __future__ import annotations

import logging
from flask import Flask, jsonify, request
from werkzeug.exceptions import RequestEntityTooLarge

from config import Config
from models import db
from database.db import init_db, get_all_settings
from routes import register_blueprints
from services.auth_service import get_current_admin, get_csrf_token, validate_csrf_token
from services.gemini_service import get_api_key_status

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)


def create_app(config_class=Config) -> Flask:
    """Create and configure the IntelliBot Flask application."""
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    init_db(app)
    register_blueprints(app)

    @app.before_request
    def enforce_csrf_protection():
        if request.method in ("POST", "PUT", "PATCH", "DELETE"):
            # /login verifies CSRF in its route handler so it can render a clean inline form error
            if request.endpoint == "auth.login":
                return None
            if not validate_csrf_token():
                return jsonify({"error": "Invalid or missing CSRF token.", "code": "CSRF_FAILED"}), 403
        return None

    @app.context_processor
    def inject_global_context():
        settings = get_all_settings()
        return {
            "app_settings": settings,
            "current_admin": get_current_admin(),
            "csrf_token": get_csrf_token,
            "gemini_status": get_api_key_status(),
        }

    @app.errorhandler(RequestEntityTooLarge)
    def handle_file_too_large(_err):
        limit_mb = app.config.get("MAX_UPLOAD_MB", 10)
        return jsonify({"error": f"Uploaded file exceeds the {limit_mb} MB size limit."}), 413

    @app.errorhandler(404)
    def handle_not_found(_err):
        if request.path.startswith("/api/"):
            return jsonify({"error": "Resource not found."}), 404
        return jsonify({"error": "Page not found."}), 404

    @app.errorhandler(500)
    def handle_server_error(err):
        app.logger.exception("Unhandled server error: %s", err)
        if request.path.startswith("/api/"):
            return jsonify({"error": "An unexpected server error occurred."}), 500
        return "Internal Server Error", 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
