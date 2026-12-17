# CineScope 8.1

Aplikacja Flask do wyszukiwania filmów i seriali. Projekt inżynierski Vladyslava Hrytsaia.

## Porównanie V8 i V8.1

W lokalnym teście na Windows sprawdzono 261 tytułów z katalogu liczącego 9 758 pozycji. Dla każdego z nich utworzono profil z jedną oceną 5/5. Trafienie oznaczało obecność innego filmu z tej samej kolekcji TMDB w pierwszej dziesiątce.

| Miara | V8 | V8.1 |
|---|---:|---:|
| Trafienia | 239/261 | 253/261 |
| Hit Rate@10 | 91,57% | 96,93% |
| MRR@10 | 0,7676 | 0,8928 |
| Mediana czasu obliczeń | 246,14 ms | 55,31 ms |

Liczba trafień wzrosła o 14, a mediana czasu obliczeń spadła o 77,53%. Wyniki dotyczą wyszukiwania filmów z tej samej kolekcji. Ocena osobistych preferencji widzów wymaga odrębnego badania.

[Metoda i ograniczenia](RAPORT_PL.md) · [Dane V8](benchmark/results/v8.csv) · [Dane V8.1](benchmark/results/new.csv)

Zestaw startowy 250 filmów nie wystarcza do odtworzenia wyników. Do powtórzenia testu potrzebny jest rozszerzony katalog z identyfikatorami kolekcji.

## Pierwsze uruchomienie

Otwórz PowerShell w katalogu z plikiem run.py. Testy wykonano na Pythonie 3.12.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

Otwórz http://127.0.0.1:5000 i utwórz konto. Nowa baza SQLite zawiera 250 filmów z data/movies.csv. Aby zachować własny katalog i oceny, przed pierwszym uruchomieniem umieść kopię zamkniętej bazy app.db obok run.py. Zachowaj oryginał. Przy aktywnym WAL użyj mechanizmu kopii zapasowej SQLite.

## Własne klucze API

Lokalne rekomendacje działają bez kluczy. Jeśli nie masz pliku .env, skopiuj .env.example jako .env. Wpisz własny TMDB_API_KEY albo TMDB_READ_TOKEN z [TMDB](https://www.themoviedb.org/settings/api) do importu i uzupełniania metadanych. Do rozmów z AI użyj oddzielnego GEMINI_API_KEY z [Google AI Studio](https://aistudio.google.com/apikey). Opcjonalnie wpisz dostępny model w GEMINI_MODEL. Uruchom serwer ponownie. Nie publikuj .env, .secret_key, app.db ani ich kopii. Pytania i kontekst rozmowy AI są wysyłane do Gemini.

Przykład importu po skonfigurowaniu TMDB w drugim terminalu:

```powershell
.\.venv\Scripts\python.exe import_tmdb.py --pages 30
```

Liczba nowych pozycji zależy od danych TMDB. Import pobiera metadane. Odtwarzacz obsługuje własne pliki użytkownika. Osadzanie zwiastunów zależy od YouTube.

## Jak sprawdzić rekomendacje

Oceń film na 4–5 gwiazdek lub dodaj go do ulubionych. W zakładce rekomendacji pod kartą znajdziesz link do najbardziej podobnego tytułu z Twojej listy, jeśli wynik podobieństwa jest dodatni. Pozycje ocenione i ulubione są pomijane. Bez pozytywnych sygnałów lista jest sortowana według popularności i oceny. Sekcja podobnych tytułów na stronie filmu korzysta osobno ze wspólnych gatunków.

## Testy i porównanie

Wykonuj polecenia w środowisku z zainstalowanymi zależnościami. W PowerShell zamiast python można użyć .\.venv\Scripts\python.exe.

```powershell
python -m unittest discover -s tests -v
python evaluate.py v8 app.db
python evaluate.py new app.db
python study.py
```

Dwa polecenia evaluate wymagają rozszerzonego katalogu z wieloma filmami jednej kolekcji. Raport i wyniki dla badanego katalogu znajdują się w RAPORT_PL.md oraz benchmark/results. Polecenia generują nowe pliki v8.csv i new.csv w katalogu głównym. study.py służy do indywidualnej oceny przydatności propozycji.

Projekt do demonstracji lokalnej. This product uses the TMDB API but is not endorsed or certified by TMDB.
