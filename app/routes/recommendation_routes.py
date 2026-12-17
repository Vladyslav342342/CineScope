from flask import Blueprint, render_template, session, redirect, url_for
from app.recommender.content_based import recommendations as build_list

rec_bp = Blueprint('recommendations', __name__)

@rec_bp.route('/recommendations')
def recommendations():
    if not session.get('user_id'):
        return redirect(url_for('auth.login'))
    movies, count = build_list(session['user_id'])
    return render_template('recommendations.html', movies=movies, count=count)
