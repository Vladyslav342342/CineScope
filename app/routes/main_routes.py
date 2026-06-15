from flask import Blueprint, render_template, request, session, redirect, url_for, flash
from app.models.database import get_db

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    search = request.args.get('search', '').strip()
    genre = request.args.get('genre', '').strip()
    page = max(int(request.args.get('page', 1)), 1)
    per_page = 24
    offset = (page - 1) * per_page
    conn = get_db()
    genres_rows = conn.execute('SELECT genre FROM movies').fetchall()
    genres = sorted({g.strip() for r in genres_rows for g in r['genre'].split('|')})
    where, params = [], []
    if search:
        where.append('(title LIKE ? OR description LIKE ? OR director LIKE ?)')
        params += [f'%{search}%', f'%{search}%', f'%{search}%']
    if genre:
        where.append('genre LIKE ?')
        params.append(f'%{genre}%')
    where_sql = 'WHERE ' + ' AND '.join(where) if where else ''
    total = conn.execute(f'SELECT COUNT(*) FROM movies {where_sql}', params).fetchone()[0]
    movies = conn.execute(f'SELECT * FROM movies {where_sql} ORDER BY rating DESC LIMIT ? OFFSET ?', params + [per_page, offset]).fetchall()
    conn.close()
    pages = (total + per_page - 1) // per_page
    return render_template('index.html', movies=movies, genres=genres, search=search, selected_genre=genre, page=page, pages=pages, total=total)

@main_bp.route('/movie/<int:movie_id>')
def movie_details(movie_id):
    conn = get_db()
    movie = conn.execute('SELECT * FROM movies WHERE id=?', (movie_id,)).fetchone()
    user_rating = None
    favorite = False
    if session.get('user_id'):
        r = conn.execute('SELECT rating FROM ratings WHERE user_id=? AND movie_id=?', (session['user_id'], movie_id)).fetchone()
        f = conn.execute('SELECT id FROM favorites WHERE user_id=? AND movie_id=?', (session['user_id'], movie_id)).fetchone()
        user_rating = r['rating'] if r else None
        favorite = bool(f)
    similar = conn.execute('SELECT * FROM movies WHERE id != ? AND genre LIKE ? ORDER BY rating DESC LIMIT 6', (movie_id, f"%{movie['genre'].split('|')[0]}%" )).fetchall() if movie else []
    conn.close()
    return render_template('movie.html', movie=movie, user_rating=user_rating, favorite=favorite, similar=similar)

@main_bp.route('/rate/<int:movie_id>', methods=['POST'])
def rate_movie(movie_id):
    if not session.get('user_id'):
        flash('Zaloguj się, aby oceniać filmy.')
        return redirect(url_for('auth.login'))
    rating = int(request.form['rating'])
    conn = get_db()
    conn.execute('INSERT OR REPLACE INTO ratings (id, user_id, movie_id, rating) VALUES ((SELECT id FROM ratings WHERE user_id=? AND movie_id=?), ?, ?, ?)',
                 (session['user_id'], movie_id, session['user_id'], movie_id, rating))
    conn.commit()
    conn.close()
    flash('Ocena została zapisana.')
    return redirect(url_for('main.movie_details', movie_id=movie_id))

@main_bp.route('/favorite/<int:movie_id>', methods=['POST'])
def toggle_favorite(movie_id):
    if not session.get('user_id'):
        flash('Zaloguj się, aby dodać film do ulubionych.')
        return redirect(url_for('auth.login'))
    conn = get_db()
    existing = conn.execute('SELECT id FROM favorites WHERE user_id=? AND movie_id=?', (session['user_id'], movie_id)).fetchone()
    if existing:
        conn.execute('DELETE FROM favorites WHERE user_id=? AND movie_id=?', (session['user_id'], movie_id))
        flash('Usunięto z ulubionych.')
    else:
        conn.execute('INSERT INTO favorites (user_id, movie_id) VALUES (?, ?)', (session['user_id'], movie_id))
        flash('Dodano do ulubionych.')
    conn.commit()
    conn.close()
    return redirect(url_for('main.movie_details', movie_id=movie_id))

@main_bp.route('/profile')
def profile():
    if not session.get('user_id'):
        return redirect(url_for('auth.login'))

    conn = get_db()

    user = conn.execute(
        'SELECT * FROM users WHERE id=?',
        (session['user_id'],)
    ).fetchone()

    ratings = conn.execute('''
        SELECT movies.title, movies.poster_url, movies.genre, ratings.rating, movies.id
        FROM ratings
        JOIN movies ON movies.id = ratings.movie_id
        WHERE ratings.user_id=?
        ORDER BY ratings.id DESC
    ''', (session['user_id'],)).fetchall()

    favorites = conn.execute('''
        SELECT movies.*
        FROM favorites
        JOIN movies ON movies.id = favorites.movie_id
        WHERE favorites.user_id=?
        ORDER BY favorites.id DESC
    ''', (session['user_id'],)).fetchall()

    ratings_count = len(ratings)
    favorites_count = len(favorites)

    genre_counter = {}
    for movie in ratings:
        for genre in movie['genre'].split('|'):
            genre = genre.strip()
            genre_counter[genre] = genre_counter.get(genre, 0) + 1

    favorite_genre = max(genre_counter, key=genre_counter.get) if genre_counter else "Brak danych"

    recent_movies = ratings[:5]

    conn.close()

    return render_template(
        'profile.html',
        user=user,
        ratings=ratings,
        favorites=favorites,
        ratings_count=ratings_count,
        favorites_count=favorites_count,
        favorite_genre=favorite_genre,
        recent_movies=recent_movies
    )