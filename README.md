# Movie Recommender – wersja dyplomowa

Aplikacja Flask do rekomendacji filmów metodą Content-Based Filtering.

Funkcje:
- katalog 250 filmów,
- wyszukiwanie i filtrowanie po gatunku,
- szczegóły filmu,
- ocena użytkownika,
- ulubione,
- rekomendacje,
- trailery YouTube,
- możliwość pobrania prawdziwych posterów i opisów z TMDB.

## Uruchomienie

```powershell
python -m pip install -r requirements.txt
python run.py
```

Otwórz: http://127.0.0.1:5000

Demo login:
- login: demo
- hasło: demo123

## Pobranie prawdziwych danych z TMDB

Bez klucza TMDB aplikacja używa bezpiecznych placeholderów z tytułami filmów. Aby pobrać prawdziwe postery, opisy, ratingi i trailery:

```powershell
$env:TMDB_API_KEY="TWOJ_KLUCZ_TMDB"
python fetch_tmdb_data.py
Remove-Item app.db
python run.py
```

Po tym aplikacja wczyta zaktualizowany plik `data/movies.csv`.
