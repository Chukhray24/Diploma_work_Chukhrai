import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import axios from 'axios';
import PetriNetList from './pages/PetriNetList';
import PetriNetEditor from './pages/PetriNetEditor';
import './App.css';

// Set axios defaults
axios.defaults.baseURL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';
axios.defaults.headers.post['Content-Type'] = 'application/json';

function App() {
  const [petriNets, setPetriNets] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchPetriNets = async () => {
      try {
        const response = await axios.get('/petri-nets/');
        setPetriNets(response.data);
        setLoading(false);
      } catch (err) {
        setError('Помилка при завантаженні мереж Петрі');
        setLoading(false);
        console.error('Error fetching Petri nets:', err);
      }
    };

    fetchPetriNets();
  }, []);

  const createNewNet = async (name) => {
    try {
      const response = await axios.post('/petri-nets/', { name });
      setPetriNets([...petriNets, response.data]);
      return response.data;
    } catch (err) {
      console.error('Error creating new Petri net:', err);
      throw err;
    }
  if (loading) {
    return <div className="loading">Завантаження...</div>;
  }

  if (error) {
    return <div className="error">{error}</div>;
  }

  return (
    <Router>
      <div className="app">
        <header className="app-header">
          <div className="container">
            <h1>Симулятор мереж Петрі</h1>
            <nav>
              <Link to="/" className="btn btn-secondary">
                Головна
              </Link>
              <Link to="/create" className="btn btn-primary">
                Створити нову
              </Link>
            </nav>
          </div>
        </header>

        <main className="app-content">
          <div className="container">
            {error && (
              <div className="card error">
                {error}
                <button onClick={() => setError(null)} className="btn btn-secondary">
                  Закрити
                </button>
              </div>
            )}

            <Routes>
              <Route 
                path="/" 
                element={
                  <PetriNetList 
                    petriNets={petriNets} 
                    loading={loading} 
                    onCreateNew={createPetriNet} 
                  />
                } 
              />
              <Route 
                path="/create" 
                element={
                  <PetriNetEditor 
                    petriNets={petriNets}
                    onCreateNew={createPetriNet} 
                  />
                } 
              />
              <Route 
                path="/net/:id" 
                element={
                  <PetriNetEditor 
                    petriNets={petriNets}
                  />
                } 
              />
              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </div>
        </main>
        <footer className="app-footer">
          <div className="container">
            <p>© {new Date().getFullYear()} Симулятор мереж Петрі</p>
          </div>
        </footer>
      </div>
    </Router>
  );
}

export default App;

export default App;
