import React, { useState } from 'react';
import './App.css';

function App() {
  const [movieTitle, setMovieTitle] = useState('');
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchRecommendations = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setRecommendations([]);

    try {
      // Replace with your Flask server URL if it's different
      const response = await fetch('http://127.0.0.1:5000/api/recommend', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ movie_title: movieTitle }),
      });

      if (!response.ok) {
        throw new Error('Failed to fetch recommendations. Check the movie title.');
      }

      const data = await response.json();
      setRecommendations(data.recommendations);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>Movie Recommendation Engine</h1>
        <p>Enter a movie title to get personalized recommendations.</p>
      </header>
      
      <main>
        <form onSubmit={fetchRecommendations}>
          <input
            type="text"
            value={movieTitle}
            onChange={(e) => setMovieTitle(e.target.value)}
            placeholder="e.g., Avatar"
            required
          />
          <button type="submit" disabled={loading}>
            {loading ? 'Searching...' : 'Get Recommendations'}
          </button>
        </form>

        {error && <div className="error-message">{error}</div>}

        {recommendations.length > 0 && (
          <div className="recommendations-container">
            <h2>Recommended for You:</h2>
            <ul>
              {recommendations.map((rec, index) => (
                <li key={index}>{rec}</li>
              ))}
            </ul>
          </div>
        )}
      </main>
    </div>
  );
}

export default App;