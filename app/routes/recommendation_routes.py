from flask import Blueprint, render_template, session, redirect, url_for, flash
from app.recommender.content_based import recommend_for_user

rec_bp = Blueprint('recommendations', __name__)

@rec_bp.route('/recommendations')
def recommendations():
    if not session.get('user_id'):
        flash('Zaloguj się, aby zobaczyć rekomendacje.')
        return redirect(url_for('auth.login'))
    movies = recommend_for_user(session['user_id'])
    return render_template('recommendations.html', movies=movies)
