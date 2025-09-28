from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re

app = Flask(__name__)
CORS(app)  # This allows your React app to make requests to the Flask server

# --- Data Loading and Model Training ---
# Load the dataset
try:
    df = pd.read_csv('movies.csv')
    # Use a subset for faster processing in this example
    df = df.head(1000)
except FileNotFoundError:
    print("Error: 'movies.csv' not found. Please download it and place it in the same directory.")
    exit()

# Preprocess the data
df['features'] = df['genres'].fillna('') + ' ' + df['keywords'].fillna('') + ' ' + df['director'].fillna('') + ' ' + df['cast'].fillna('')
df['features'] = df['features'].apply(lambda x: re.sub(r'[^a-zA-Z0-9\s]', '', x.lower()))

# Create the TF-IDF vectorizer
tfidf_vectorizer = TfidfVectorizer(stop_words='english')
tfidf_matrix = tfidf_vectorizer.fit_transform(df['features'])

# Calculate the cosine similarity matrix
cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)

# Create a mapping from movie title to its index
title_to_index = {title: i for i, title in enumerate(df['title'])}

def get_recommendations(movie_title, cosine_sim_matrix=cosine_sim, df=df, indices=title_to_index):
    """
    Generates movie recommendations based on a given movie title.
    """
    if movie_title not in indices:
        return [] # Return an empty list if the movie is not found

    # Get the index of the movie that matches the title
    movie_index = indices[movie_title]

    # Get the pairwise similarity scores of all movies with that movie
    sim_scores = list(enumerate(cosine_sim_matrix[movie_index]))

    # Sort the movies based on the similarity scores
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)

    # Get the scores of the 10 most similar movies (excluding itself)
    sim_scores = sim_scores[1:11]

    # Get the movie indices
    movie_indices = [i[0] for i in sim_scores]

    # Return the titles of the top 10 recommended movies
    return df['title'].iloc[movie_indices].tolist()

# --- API Endpoint ---
@app.route('/api/recommend', methods=['POST'])
def recommend():
    data = request.json
    movie_title = data.get('movie_title')
    
    if not movie_title:
        return jsonify({"error": "No movie title provided"}), 400

    recommendations = get_recommendations(movie_title)
    
    if not recommendations:
        return jsonify({"message": "Movie not found or no recommendations available"}), 404

    return jsonify({"recommendations": recommendations})

if __name__ == '__main__':
    app.run(debug=True)