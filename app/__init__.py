from flask import Flask
from app.models.database import init_db

def create_app():
    app = Flask(__name__)
    app.secret_key = "secret"

    init_db()

    from .routes.main_routes import main_bp
    from .routes.auth_routes import auth_bp
    from .routes.recommendation_routes import rec_bp
    from .routes.chat_routes import chat_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(rec_bp)
    app.register_blueprint(chat_bp)

    return app