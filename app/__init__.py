import os,secrets
from flask import Flask, session, request, abort, g
from app.config import BASE_DIR
from app.models.database import init_db
from app.i18n import DEFAULTS,translate,genre_name
from app.localization import display_metadata

def create_app():
    app=Flask(__name__)
    key=os.getenv('FLASK_SECRET_KEY')
    if not key:
        path=BASE_DIR/'.secret_key'
        if not path.exists(): path.write_text(secrets.token_hex(32),encoding='utf8')
        key=path.read_text(encoding='utf8').strip()
    app.secret_key=key
    app.config.update(SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SAMESITE='Lax')
    init_db()
    @app.get("/favicon.ico")
    def favicon(): return app.send_static_file("favicon.ico")
    @app.before_request
    def csrf():
        if request.method=='POST' and not secrets.compare_digest(session.get('csrf','missing'),request.form.get('csrf','')):
            abort(400)
    @app.context_processor
    def context():
        session.setdefault('csrf',secrets.token_urlsafe(24))
        prefs={**DEFAULTS,**session.get('prefs',{})}
        lang=prefs['lang']
        g.localized_titles = getattr(g,'localized_titles',{})
        def localized(movie):
            mid=movie['id']
            if mid not in g.localized_titles:
                g.localized_titles[mid]=display_metadata(movie,lang)
            return g.localized_titles[mid]
        return dict(prefs=prefs, t=lambda k:translate(k,lang),genre_label=lambda k:genre_name(k,lang),csrf=session['csrf'],localized=localized)
    from .routes.main_routes import main_bp
    from .routes.auth_routes import auth_bp
    from .routes.recommendation_routes import rec_bp
    from .routes.chat_routes import chat_bp
    from .routes.discussion_routes import discussion_bp
    from app.player import bp as player_bp
    for bp in (player_bp,main_bp,auth_bp,rec_bp,chat_bp,discussion_bp): app.register_blueprint(bp)
    from app.identity import bp as identity_bp
    app.register_blueprint(identity_bp)
    from app.facts import bp as facts_bp
    app.register_blueprint(facts_bp)
    from flask import render_template
    from werkzeug.exceptions import HTTPException
    app.config["MAX_CONTENT_LENGTH"]=18*1024**2
    @app.errorhandler(HTTPException)
    def failure(error):
        response=error.get_response()
        code=error.code
        key="err"+str(code) if code in (400,403,404,405,413,500,503) else "errOther"
        response.set_data(render_template("error.html",code=code,key=key))
        return response
    return app
