import os
from flask import Flask


def create_app():
    app = Flask(__name__)

    app.config["SECRET_KEY"] = os.environ.get(
        "SECRET_KEY",
        "newsbrief-ai-development-secret-key"
    )

    app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024

    from app.database import create_tables
    create_tables()

    from app.routes import main
    app.register_blueprint(main)

    from app.auth import auth
    app.register_blueprint(auth)

    return app