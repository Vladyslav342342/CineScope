from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from app.models.database import get_db

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username'].strip()
        email = request.form['email'].strip()
        password = request.form['password']
        conn = get_db()
        try:
            conn.execute('INSERT INTO users (username, email, password) VALUES (?, ?, ?)',
                         (username, email, generate_password_hash(password)))
            conn.commit()
            flash('Konto zostało utworzone. Możesz się zalogować.')
            return redirect(url_for('auth.login'))
        except Exception:
            flash('Użytkownik lub email już istnieje.')
        finally:
            conn.close()
    return render_template('register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']
        conn = get_db()
        user = conn.execute('SELECT * FROM users WHERE username=?', (username,)).fetchone()
        conn.close()
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash('Zalogowano pomyślnie.')
            return redirect(url_for('main.index'))
        flash('Nieprawidłowy login lub hasło.')
    return render_template('login.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('Wylogowano.')
    return redirect(url_for('main.index'))
