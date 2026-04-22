import React, { useState, useEffect } from 'react';
import axios from 'axios';
import LoginForm from './components/LoginForm';
import RegisterForm from './components/RegisterForm';
import FeatureRequestForm from './components/FeatureRequestForm';
import FeatureRequestList from './components/FeatureRequestList';
import Dashboard from './components/Dashboard';
import './App.css';

const API_BASE_URL = 'http://localhost:5000/api';

function App() {
  const [error, setError] = useState(null);
  const [currentUser, setCurrentUser] = useState(null);
  const [showRegister, setShowRegister] = useState(false);
  const [showDashboard, setShowDashboard] = useState(false);

  useEffect(() => {
    checkAuth();
  }, []);

  const checkAuth = () => {
    axios.get(`${API_BASE_URL}/auth/me`, { withCredentials: true })
      .then(response => {
        setCurrentUser(response.data);
      })
      .catch(err => {
        setCurrentUser(null);
      });
  };

  const handleLogin = (userData) => {
    setCurrentUser(userData);
    setError(null);
    setShowRegister(false);
  };

  const handleRegister = (userData) => {
    setCurrentUser(userData);
    setError(null);
    setShowRegister(false);
  };

  const handleLogout = () => {
    axios.post(`${API_BASE_URL}/auth/logout`, {}, { withCredentials: true })
      .then(() => {
        setCurrentUser(null);
        setError(null);
      })
      .catch(err => {
        console.error('Error logging out:', err);
        setError('Failed to logout');
      });
  };

  const handleCreateFeatureRequest = (formData) => {
    if (!currentUser) {
      setError('Please login first');
      return;
    }
    
    return axios.post(`${API_BASE_URL}/feature-requests/`, formData, { withCredentials: true })
      .then(response => {
        setError(null);
        return response.data;
      })
      .catch(err => {
        console.error('Error creating feature request:', err);
        setError(err.response?.data?.error || 'Failed to create feature request');
        throw err;
      });
  };

  const handleVote = (frId) => {
    return axios.post(`${API_BASE_URL}/votes/`, {
      feature_request_id: frId
    }, { withCredentials: true })
      .then(() => {
        setError(null);
      })
      .catch(err => {
        console.error('Error voting:', err);
        setError(err.response?.data?.error || 'Failed to vote');
        throw err;
      });
  };

  const handleUnvote = (frId) => {
    return axios.delete(`${API_BASE_URL}/votes/${frId}`, { withCredentials: true })
      .then(() => {
        setError(null);
      })
      .catch(err => {
        console.error('Error unvoting:', err);
        setError(err.response?.data?.error || 'Failed to unvote');
        throw err;
      });
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>FeatureBoard</h1>
        <p>Feature Request Management System</p>
        {currentUser && (
          <div className="current-user">
            Current User: {currentUser.username} (ID: {currentUser.id})
            <button className="dashboard-button" onClick={() => setShowDashboard(!showDashboard)}>
              {showDashboard ? 'Hide Dashboard' : 'Show Dashboard'}
            </button>
            <button className="logout-button" onClick={handleLogout}>Logout</button>
          </div>
        )}
      </header>
      
      {error && (
        <div className="error-message">
          {error}
        </div>
      )}
      
      <main className="App-main">
        {!currentUser && (
          <div className="auth-container">
            {showRegister ? (
              <RegisterForm onRegister={handleRegister} />
            ) : (
              <LoginForm onLogin={handleLogin} />
            )}
            <p className="auth-switch">
              {showRegister ? (
                <span>Already have an account? <button onClick={() => setShowRegister(false)}>Login</button></span>
              ) : (
                <span>Don't have an account? <button onClick={() => setShowRegister(true)}>Register</button></span>
              )}
            </p>
          </div>
        )}
        {currentUser && showDashboard && (
          <Dashboard />
        )}
        {currentUser && (
          <FeatureRequestForm onSubmit={handleCreateFeatureRequest} />
        )}
        <FeatureRequestList 
          onVote={handleVote}
          onUnvote={handleUnvote}
          isAuthenticated={!!currentUser}
        />
      </main>
    </div>
  );
}

export default App;
