from flask import Flask
from .config import SECRET_KEY


def create_app():
    app = Flask(__name__)
    app.secret_key = SECRET_KEY

    from .routes.main_routes import main_bp
    from .routes.auth_routes import auth_bp
    from .routes.recommendation_routes import rec_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(rec_bp)
    return app
