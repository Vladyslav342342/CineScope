from flask import Blueprint,render_template,session,redirect,url_for
from app.recommender.content_based import recommend_for_user
rec_bp=Blueprint('recommendations',__name__)
@rec_bp.route('/recommendations')
def recommendations():
    if not session.get('user_id'): return redirect(url_for('auth.login'))
    return render_template('recommendations.html',movies=recommend_for_user(session['user_id']))
