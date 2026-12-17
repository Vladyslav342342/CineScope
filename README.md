# CineScope — Movie Recommender System (Localization & Genre Navigation update)

University diploma project: *Projekt i implementacja aplikacji webowej do rekomendacji filmów z wykorzystaniem Content-Based Filtering*.

## What is new
- Separate Movies, TV series, Animation and Anime catalogue tabs, with genre, year, search and sorting.
- English by default; Polish, German and Ukrainian interface, localized catalogue titles and synopses when available from TMDB.
- Click any genre chip on a card or detail page to open the corresponding genre-filtered catalogue. Genre, year and sort dropdowns apply immediately.
- Theme, accent colour, card shape and density settings saved per account.
- TMDB poster links, full available English overviews, ratings, trailers, movie/TV details.
- Local accounts, favourites, ratings and viewing history in SQLite.
- Content-based recommendations: genre-weighted TF-IDF and cosine similarity applied to a bounded candidate set.
- Gemini-first title identification from free-text descriptions, then local catalogue matching. Local search is used if Gemini fails or is not configured.
- Recently Added is the default catalogue sort, independently of release year. New rows get an immutable UTC insertion timestamp; legacy rows without recorded dates use their IDs only as a deterministic fallback.
- Private, film-specific Gemini conversations with separate spoiler/no-spoiler histories and a clear-history button.
- Shared film rooms for signed-in accounts, with automatic 4-second refresh, spoiler-marked posts, self-deletion and a report-recording function. This is a shared room, not random private matching.
- Indexed SQLite catalogue; FTS5 search when supported.
- Incremental TMDB importer. Existing local IDs are preserved; unambiguous old poster or title/year matches are reused.

## Uruchomienie / Запуск (Windows, Visual Studio Code)

1. Stop the previous Flask server with Ctrl+C.
2. Extract this ZIP into a **new folder**. Open the folder containing run.py in VS Code.
3. **To keep your accounts and ratings:** copy your previous `app.db` into the new folder, beside `run.py`. Keep the old copy as a backup. Never delete the database. If the old server used SQLite WAL, stop it first and ensure the database is closed. Do not copy a running database by ordinary file copy.
4. In PowerShell:

   ```powershell
   python -m pip install -r requirements.txt
   Copy-Item .env.example .env
   ```

5. Open `.env` in VS Code, enter your private fresh TMDB API key. Use either `TMDB_API_KEY` (v3 key) or `TMDB_READ_TOKEN` (read access token). The optional Gemini key is separate. Never commit `.env`.
6. Start the website:

   ```powershell
   python run.py
   ```

   Open http://127.0.0.1:5000. If the database is new, create a user account; the included 250-title CSV seeds the catalogue without any API key.

## Import titles from TMDB

Open a second VS Code PowerShell terminal in the same project folder. Use a valid TMDB key.

### Recommended for diploma demonstration: first broad import

```powershell
python import_tmdb.py --pages 30
```

This imports up to 30 pages each of popular movies, TV, animated movies, animated TV, Japanese animated movies, and Japanese animated TV. Categories overlap and are deduplicated. It does **not** guarantee a particular number of unique titles. The catalogue grows incrementally and can be browsed while the importer runs. Details and a trailer are retrieved and cached when you open a newly imported title. Missing descriptions/posters depend on TMDB.

Increase breadth if necessary:

```powershell
python import_tmdb.py --pages 100
```

### Full available regular TMDB catalogue

```powershell
python import_tmdb.py --all
```

Full mode downloads the recent official movie and TV daily JSON.gz ID exports, then requests metadata for each available ID. Adult entries are excluded. Anime and animation are classified from genre and original language. The anime rule (Japanese-language animation) is an approximation, not an official universal anime taxonomy.

This can take days or longer; availability and rate limits depend on TMDB. It is not a one-click instant download of video files. Press Ctrl+C to stop; committed rows remain in SQLite. Re-run the same command to continue. Records with saved details are skipped. The script retries transient errors and stops on authentication failures.

For a small full-mode trial:
```powershell
python import_tmdb.py --all --limit 100
```
For movies or TV separately:
```powershell
python import_tmdb.py --all --type movie
python import_tmdb.py --all --type tv
```

Use `--date YYYY-MM-DD` for a specific recent export. Use `--refresh` only if you deliberately want to revisit existing full-detail entries. TMDB ID export snapshots are temporary and do not contain descriptions or posters themselves.

## Data and migration
- Keep the original `app.db` backup. The migration adds columns and tables in place; it never drops users, ratings or favourites.
- Titles that cannot be matched reliably to a legacy row may coexist as separate records rather than risking incorrect user associations.
- A fresh database contains the original 250 films from the supplied CSV.
- No personal database or credentials are bundled in this archive.
- English metadata is kept unchanged for the content-based recommendation algorithm. Polish, German and Ukrainian titles/synopses are fetched on demand from TMDB and cached separately in SQLite; unavailable fields fall back to the existing English text.
- Posters are linked from TMDB rather than downloaded to the computer. Trailer links are official YouTube trailer URLs where available, or a clearly labelled YouTube search link. The player supports your own local video files. See START_RU.md.
- The optional Gemini assistant may be limited by its API quota. Local TF-IDF remains available; it works best with English descriptions.
- Recommendations use a shortlist (not a dense all-catalogue similarity matrix), balancing speed and relevance. Results have not yet been evaluated with a formal accuracy metric.

## Tests

```powershell
python -m unittest discover -s tests -v
```

The automated tests cover catalogue queries, account creation/login, ratings, favourites, recommendations, preferences, and simulated TMDB deduplication/classification. A copy of the previous SQLite database was also migrated and checked for identical user, rating and favourite rows. Live TMDB/Gemini calls must be verified with your own key.

## TMDB attribution

This product uses the TMDB API but is not endorsed or certified by TMDB.

TMDB: https://www.themoviedb.org/
API docs: https://developer.themoviedb.org/docs/getting-started
Daily exports: https://developer.themoviedb.org/docs/daily-id-exports
Rate limits: https://developer.themoviedb.org/docs/rate-limiting

Do not publish your API keys or personal database. Follow TMDB's current API terms and attribution requirements when publishing or deploying the site. Review the approved logos at https://www.themoviedb.org/about/logos before public release.

## Community and AI demonstration

If you already installed the previous CineScope archive, **stop Flask**, extract this new archive into another folder and copy your existing `app.db` and your private `.env` into that folder. Keep the old folder unchanged as backup. The database is migrated automatically when starting `run.py`; ratings, accounts, favourites and imported titles are retained. The app does not download the catalogue again automatically.

To enable AI, add a separate Gemini key to your private `.env` (not the TMDB key). In Google AI Studio use a valid model available to your API project. Default is `GEMINI_MODEL=gemini-3.5-flash-lite`. If Gemini is unavailable, title search uses local recommendations; the AI discussion page displays a clear error rather than simulating another user or AI response.

1. Open a movie and click **Discuss with AI**. Ask about themes or characters, then switch to the separate spoiler-enabled chat for discussion of the ending. The model uses the selected title, local movie metadata and up to 12 previous messages. User questions and recent conversation are sent to Gemini; account credentials are not. AI statements and spoiler avoidance are not guaranteed to be accurate.
2. Open **Movie community**. Create a second account using a private/incognito browser window on the same computer. Open the same title's room from both accounts, send a message, then wait up to four seconds to see it in the other window. Mark a message as containing spoilers before sending.
3. Users can delete their own messages and record a report about another message. Reports are stored in the database; there is no moderation dashboard or automatic review yet. This prototype is intended for a local diploma demo, not unrestricted public deployment. A network deployment, administration, authentication hardening, privacy policy and moderation are further work.
4. Open Settings → Українська and save. UI text, genre labels and available TMDB titles and synopses become Ukrainian. Missing translations fall back to the English original.
5. The initial import date of rows from the older app is unknown; new data records the actual UTC date at first insertion, which does not change on reimport.

## Test status of this update
Seven automated test methods cover registration, ratings, favourites, recommendations, catalogue filters, Ukrainian settings, immutable added dates, simulated Gemini output, isolated AI histories, two-account community messaging, reporting, authorization and deletion. The API tests use mocks: real Gemini/TMDB requests with your own keys still need testing. Commercial video files and AI image generation are not included.

## Localization and clickable genres (v4)
- Stop Flask and the importer before copying your current database and private environment file to the extracted update folder. Start the new version normally; the new cache table is created automatically without deleting the catalogue.
- Select English, Polish, German or Ukrainian in Settings, then open a title. With a valid TMDB key, available translated titles and descriptions are loaded on demand, without holding up initial page rendering. Visible cards are translated with a maximum of three simultaneous browser requests; cached translations appear immediately on later visits.
- Only viewed content is translated, not the entire catalogue. The locale cache expires after 30 days. The local English metadata and ratings stay unchanged. Legacy rows lacking a TMDB ID are matched conservatively by title and year; if no unique match or translated overview exists, the original text remains.
- Cached translated titles and overviews are included in catalogue search. Not-yet-fetched translations are not indexed. Movie poster imagery itself is not translated.
- Click a genre tag to navigate to the filter results (the current catalogue category is retained). Selecting genre, year or sort in the dropdown applies the filter automatically.
- The previous developer-key prompt has been removed from the public discussion view. An attempted AI request without working credentials displays a neutral availability message.
- Ten automated tests passed, including localization via mocked TMDB, caching, fallback, preserved original metadata, and clickable genre URLs. Live API calls with your own key and the visual layout in your local browser remain to be verified.
