import os

from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy

from .config import Config

db = SQLAlchemy()


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config())

    db.init_app(app)

    # Simple landing route so something shows on http://localhost:5000/
    @app.route("/", methods=["GET"])
    def index():
        return (
            jsonify(
                {
                    "message": "Job Portal API is running",
                    "try_these": {
                        "health": "/health",
                        "register": "/api/auth/register",
                        "login": "/api/auth/login",
                        "me": "/api/auth/me",
                        "list_jobs": "/api/jobs/",
                    },
                }
            ),
            200,
        )

    # Register blueprints
    from .auth import auth_bp
    from .routes.jobs import jobs_bp
    from .routes.applications import applications_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(jobs_bp, url_prefix="/api/jobs")
    app.register_blueprint(applications_bp, url_prefix="/api/applications")

    # Simple health check
    @app.route("/health", methods=["GET"])
    def health_check():
        return jsonify({"status": "ok"}), 200

    # Global error handlers
    @app.errorhandler(400)
    def bad_request(err):
        return jsonify({"error": "Bad Request", "message": str(err)}), 400

    @app.errorhandler(401)
    def unauthorized(err):
        return jsonify({"error": "Unauthorized", "message": str(err)}), 401

    @app.errorhandler(403)
    def forbidden(err):
        return jsonify({"error": "Forbidden", "message": str(err)}), 403

    @app.errorhandler(404)
    def not_found(err):
        return jsonify({"error": "Not Found", "message": "Resource not found"}), 404

    @app.errorhandler(500)
    def internal_error(err):
        return (
            jsonify(
                {"error": "Internal Server Error", "message": "Something went wrong"}
            ),
            500,
        )

    return app


