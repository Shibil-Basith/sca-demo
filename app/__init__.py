from pathlib import Path

from flask import Flask, jsonify
from werkzeug.exceptions import HTTPException

from .config import Config
from .extensions import cors, db, limiter, ma
from .routes import api


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)

    if test_config:
        app.config.update(test_config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    cors.init_app(app)
    db.init_app(app)
    ma.init_app(app)
    limiter.init_app(app)

    # Import models so SQLAlchemy registers them before create_all().
    from . import models  # noqa: F401

    with app.app_context():
        db.create_all()

    app.register_blueprint(api)

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        return jsonify({"error": error.name, "message": error.description}), error.code

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        app.logger.exception("Unhandled application error")
        return jsonify({
            "error": "Internal Server Error",
            "message": "An unexpected error occurred.",
        }), 500

    return app
