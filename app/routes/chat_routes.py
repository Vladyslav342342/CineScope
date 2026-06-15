from flask import Blueprint, render_template, request, session, redirect, url_for
from app.models.database import get_db

import os
import re
import google.generativeai as genai

genai.configure(api_key=os.environ.get("GOOGLE_API_KEY"))
model = genai.GenerativeModel("gemini-2.5-flash")

chat_bp = Blueprint('chat', __name__)

@chat_bp.route('/chat', methods=['GET', 'POST'])
def chat():
    if not session.get('user_id'):
        return redirect(url_for('auth.login'))

    answer = None
    movies = []

    if request.method == 'POST':
        user_message = request.form.get('message', '').lower()

        conn = get_db()

        all_movies = conn.execute(
            "SELECT id, title, year, genre, rating, description FROM movies ORDER BY rating DESC LIMIT 250"
        ).fetchall()

        movie_list = ""
        for movie in all_movies:
            movie_list += (
                f"{movie['title']} ({movie['year']}) | "
                f"{movie['genre']} | "
                f"rating: {movie['rating']} | "
                f"{movie['description'][:160]}\n"
            )

        try:
            response = model.generate_content(
    f"""
    You are an intelligent movie recommendation assistant.

    User description:
    {user_message}

    Available movies:
    {movie_list}

    Instructions:

    1. First identify the movie that best matches the user's description.
    2. Then recommend similar movies from the database.
    3. If the movie belongs to a series, recommend the entire series in chronological order.
    4. Explain your choice briefly in Polish.
    5. At the end ALWAYS write:

    TITLES: movie1; movie2; movie3; movie4; movie5

    Use only movie titles from the available movie list.
    """
)

            answer = response.text

            titles_match = re.search(r"TITLES:\s*(.*)", answer, re.IGNORECASE | re.DOTALL)

            selected_titles = []

            if titles_match:
                raw_titles = titles_match.group(1)
                selected_titles = [t.strip() for t in raw_titles.split(";") if t.strip()]

            movies = []

            for title in selected_titles:
                found = conn.execute(
                    "SELECT * FROM movies WHERE lower(title) LIKE ? LIMIT 1",
                    (f"%{title.lower()}%",)
                ).fetchone()

                if found:
                    movies.append(found)

            if not movies:
                movies = conn.execute(
                    "SELECT * FROM movies ORDER BY rating DESC LIMIT 5"
                ).fetchall()

        except Exception as e:
            answer = f"Błąd Gemini AI: {e}"
            movies = conn.execute(
                "SELECT * FROM movies ORDER BY rating DESC LIMIT 5"
            ).fetchall()

        conn.close()

    return render_template(
        'chat.html',
        answer=answer,
        movies=movies
    )