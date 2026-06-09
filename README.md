Movie Recommender System

Bachelor's Diploma Project

Project Description

Movie Recommender System is a web application developed as a diploma project. The goal of the project is to create a recommendation system that analyzes user preferences and generates personalized movie recommendations using machine learning techniques.

The application enables users to browse movies, view detailed information, rate films, save favorites, and receive recommendations based on content similarity.

Technologies
Python 3
Flask
SQLite
Scikit-learn
Pandas
HTML5 / CSS3
TMDB API
Content-Based Filtering
Main Features
Movie catalog (250+ movies)
Search and genre filtering
Movie details page
User ratings
Favorite movies
Personalized recommendations
YouTube trailers
TMDB integration
Modern responsive dark UI
Recommendation Method

The recommendation engine is based on the Content-Based Filtering approach.

Movie descriptions and genres are transformed using TF-IDF vectorization. Cosine similarity is then used to identify movies with similar characteristics and generate recommendations tailored to the user's interests.

Project Architecture

Application Layer:

Flask Web Application

Data Layer:

SQLite Database
CSV Movie Dataset

External Services:

TMDB API
YouTube Trailers
Installation
python -m pip install -r requirements.txt
python run.py

Open:

http://127.0.0.1:5000

Demo Account

Login: demo

Password: demo123

TMDB Integration

To download real movie posters, ratings, descriptions and trailers:

$env:TMDB_API_KEY="YOUR_TMDB_API_KEY"
python fetch_tmdb_data.py
Remove-Item app.db
python run.py
Author

Vladyslav Hrytsai
