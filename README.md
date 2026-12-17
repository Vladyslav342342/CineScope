# \# CineScope — Movie Recommender System

# 

# \*\*Version 8.0\*\*

# 

# University engineering diploma project.

# 

# \*\*Project title:\*\* Projekt i implementacja aplikacji webowej do rekomendacji filmów z wykorzystaniem Content-Based Filtering.

# 

# \*\*Author:\*\* Vladyslav Hrytsai

# 

# \## About the project

# 

# CineScope is a web application designed to help users discover movies, TV series, animation and anime through personalized recommendations, advanced catalogue filtering and artificial intelligence.

# 

# \## Main features

# 

# \- Movies, TV series, animation and anime catalogues.

# \- Personalized content-based recommendations.

# \- Search, genre filters, release year filters and sorting.

# \- User registration and authentication.

# \- Personal ratings, favourites and viewing history.

# \- Movie descriptions, posters, trailers and additional information.

# \- AI-powered movie identification using Google Gemini.

# \- AI discussions about movies.

# \- Community discussion rooms with spoiler protection.

# \- Customizable interface, themes and accent colours.

# \- English, Polish, German and Ukrainian localization.

# \- Incremental catalogue expansion using TMDB API.

# 

# \## Technologies

# 

# | Technology | Purpose |

# |---|---|

# | Python | Backend development |

# | Flask | Web application framework |

# | SQLite | Database |

# | HTML | Website structure |

# | CSS | Interface design |

# | JavaScript | Interactive functionality |

# | Pandas | Data processing |

# | TF-IDF | Text feature extraction |

# | Cosine Similarity | Content similarity calculation |

# | TMDB API | Movie metadata and catalogue |

# | Google Gemini API | Artificial intelligence |

# | Git \& GitHub | Version control |

# 

# \## Recommendation system

# 

# The application uses Content-Based Filtering to recommend similar titles based on their characteristics.

# 

# The recommendation process includes:

# 

# 1\. Processing movie descriptions and genres.

# 2\. Converting textual information into numerical vectors using TF-IDF.

# 3\. Calculating similarity using Cosine Similarity.

# 4\. Selecting and displaying relevant recommendations.

# 

# The local recommendation system does not require a Gemini API key.

# 

# \## Installation and setup

# 

# \### 1. Clone the repository

# 

# ```bash

# git clone https://github.com/Vladyslav342342/CineScope.git

# cd CineScope

# ```

# 

# \### 2. Install dependencies

# 

# Python must be installed on your computer.

# 

# ```bash

# python -m pip install -r requirements.txt

# ```

# 

# \### 3. Obtain your own API keys

# 

# For security reasons, personal API keys are not included in this repository.

# 

# To enable all external features, obtain your own API credentials:

# 

# \- TMDB API: https://www.themoviedb.org/settings/api

# \- Google Gemini API: https://aistudio.google.com/apikey

# 

# TMDB is used for movie information, posters, translations and catalogue expansion.

# 

# Google Gemini is used for AI-powered movie identification and discussions.

# 

# \### 4. Configure environment variables

# 

# Create a file named `.env` in the main project directory, next to `run.py`.

# 

# Add your personal API keys:

# 

# ```env

# TMDB\_API\_KEY=YOUR\_TMDB\_API\_KEY

# GEMINI\_API\_KEY=YOUR\_GEMINI\_API\_KEY

# ```

# 

# Replace the placeholder values with your actual API keys.

# 

# Never publish your `.env` file or share your private API credentials.

# 

# \### 5. Start the application

# 

# ```bash

# python run.py

# ```

# 

# Open the following address in your browser:

# 

# http://127.0.0.1:5000

# 

# Create a new user account to access personalized features.

# 

# \## Movie catalogue

# 

# The application includes an initial dataset of approximately 250 movies.

# 

# The development version contains approximately 9,758 catalogue entries. The original development database is not included in this repository for privacy reasons.

# 

# To expand your local catalogue, open another terminal in the project directory.

# 

# \### Basic import

# 

# ```bash

# python import\_tmdb.py --pages 30

# ```

# 

# \### Extended import

# 

# ```bash

# python import\_tmdb.py --pages 100

# ```

# 

# \### Full available catalogue import

# 

# ```bash

# python import\_tmdb.py --all

# ```

# 

# \### Import only movies

# 

# ```bash

# python import\_tmdb.py --all --type movie

# ```

# 

# \### Import only TV series

# 

# ```bash

# python import\_tmdb.py --all --type tv

# ```

# 

# The number of imported titles depends on available TMDB data. Full catalogue imports may require significant time.

# 

# Existing records are preserved during incremental imports.

# 

# \## Database and privacy

# 

# The application uses SQLite to store:

# 

# \- Movie and TV catalogue.

# \- User accounts.

# \- Ratings and favourites.

# \- Viewing history.

# \- User preferences.

# \- Community messages.

# \- AI conversation history.

# 

# The local database is created when required.

# 

# Personal databases, API keys and private configuration files are excluded from this repository.

# 

# Do not delete an existing database if you want to preserve your accounts, ratings and imported catalogue.

# 

# \## Testing

# 

# Run automated tests using:

# 

# ```bash

# python -m unittest discover -s tests -v

# ```

# 

# The test suite covers core application functionality, including authentication, recommendations, catalogue filtering, localization and community features.

# 

# Live external API functionality requires valid personal API credentials.

# 

# \## Limitations

# 

# \- External features depend on TMDB and Gemini availability and API limits.

# \- Some titles may have incomplete metadata or missing translations.

# \- Recommendation accuracy has not yet been formally evaluated.

# \- The application does not provide copyrighted commercial movie files.

# \- The project is intended primarily for educational purposes and local demonstration.

# 

# \## TMDB attribution

# 

# This product uses the TMDB API but is not endorsed or certified by TMDB.

# 

# \- TMDB: https://www.themoviedb.org/

# \- TMDB documentation: https://developer.themoviedb.org/docs/getting-started

# 

# \## Author

# 

# \*\*Vladyslav Hrytsai\*\*

# 

# Collegium Da Vinci — Informatyka

# 

# Engineering diploma project, 2026.

# 

# GitHub: https://github.com/Vladyslav342342

# 

# \---

# 

# CineScope © 2026 — Educational project.

