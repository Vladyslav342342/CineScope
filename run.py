import os
from app import create_app, gemini, tmdb
from app.models.database import get_db, DATABASE
app = create_app()
if __name__ == '__main__':
    print("Database:",DATABASE.resolve())
    with get_db() as db:
        print("Catalogue:",dict(db.execute("SELECT category,count(*) FROM movies GROUP BY category")))
    print("TMDB credentials:", "present" if tmdb.configured() else "missing")
    source=next((k for k in ('GEMINI_API_KEY','GOOGLE_API_KEY') if os.getenv(k)), 'missing')
    print("Gemini credential:",source,"| model:",gemini.model_name())
    app.run(host='127.0.0.1',port=5000,debug=False)
