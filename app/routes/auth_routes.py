import sqlite3
from flask import Blueprint,render_template,request,redirect,url_for,session,flash
from werkzeug.security import generate_password_hash,check_password_hash
from app.models.database import get_db
from app.i18n import DEFAULTS
auth_bp=Blueprint('auth',__name__)
@auth_bp.route('/register',methods=['GET','POST'])
def register():
    if request.method=='POST':
        username=request.form.get('username','').strip(); email=request.form.get('email','').strip(); password=request.form.get('password','')
        if not 2<=len(username)<=60 or not 6<=len(password)<=128 or '@' not in email:
            flash('invalid'); return render_template('register.html')
        try:
            with get_db() as conn: conn.execute('INSERT INTO users(username,email,password) VALUES (?,?,?)',(username,email,generate_password_hash(password)))
            flash('registered'); return redirect(url_for('auth.login'))
        except sqlite3.IntegrityError: flash('duplicate')
    return render_template('register.html')
@auth_bp.route('/login',methods=['GET','POST'])
def login():
    if request.method=='POST':
        with get_db() as conn:
            user=conn.execute('SELECT * FROM users WHERE username=?',(request.form.get('username','').strip(),)).fetchone()
            if user and check_password_hash(user['password'],request.form.get('password','')):
                prefs=conn.execute('SELECT * FROM preferences WHERE user_id=?',(user['id'],)).fetchone()
                guest=session.get('prefs',DEFAULTS)
                session.clear(); session['user_id']=user['id']; session['username']=user['username']
                session['prefs']={k:prefs[k] for k in DEFAULTS} if prefs else guest
                flash('welcome'); return redirect(url_for('main.index'))
        flash('bad_login')
    return render_template('login.html')
@auth_bp.route('/logout',methods=['POST'])
def logout():
    prefs=session.get('prefs',DEFAULTS); session.clear(); session['prefs']=prefs
    flash('signout'); return redirect(url_for('main.index'))
