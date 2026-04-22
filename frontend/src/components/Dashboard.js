import React, { useState, useEffect } from 'react';
import PropTypes from 'prop-types';
import axios from 'axios';
import './Dashboard.css';

const API_BASE_URL = 'http://localhost:5000/api';

function Dashboard() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardStats();
  }, []);

  const fetchDashboardStats = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/analytics/dashboard`, {
        withCredentials: true
      });
      setStats(response.data);
      setLoading(false);
    } catch (error) {
      console.error('Error fetching dashboard stats:', error);
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="dashboard">Loading...</div>;
  }

  if (!stats) {
    return <div className="dashboard">Error loading dashboard</div>;
  }

  return (
    <div className="dashboard">
      <h2>Analytics Dashboard</h2>
      
      <div className="stats-grid">
        <div className="stat-card">
          <h3>Total Feature Requests</h3>
          <p className="stat-value">{stats.total_feature_requests}</p>
        </div>
        
        <div className="stat-card">
          <h3>Total Users</h3>
          <p className="stat-value">{stats.total_users}</p>
        </div>
        
        <div className="stat-card">
          <h3>Total Votes</h3>
          <p className="stat-value">{stats.total_votes}</p>
        </div>
        
        <div className="stat-card">
          <h3>Total Comments</h3>
          <p className="stat-value">{stats.total_comments}</p>
        </div>
      </div>
      
      <div className="dashboard-sections">
        <div className="dashboard-section">
          <h3>Status Distribution</h3>
          <div className="status-bars">
            {Object.entries(stats.status_distribution).map(([status, count]) => (
              <div key={status} className="status-bar">
                <span className="status-label">{status.replace('_', ' ')}</span>
                <div className="bar-container">
                  <div 
                    className="bar-fill"
                    style={{
                      width: `${(count / stats.total_feature_requests) * 100}%`,
                      backgroundColor: getStatusColor(status)
                    }}
                  />
                </div>
                <span className="status-count">{count}</span>
              </div>
            ))}
          </div>
        </div>
        
        <div className="dashboard-section">
          <h3>Top Voted Features</h3>
          <ul className="top-list">
            {stats.top_voted.map((item, index) => (
              <li key={item.id} className="top-item">
                <span className="top-rank">#{index + 1}</span>
                <span className="top-title">{item.title}</span>
                <span className="top-votes">{item.votes} votes</span>
              </li>
            ))}
          </ul>
        </div>
        
        <div className="dashboard-section">
          <h3>Recent Activity</h3>
          <ul className="recent-list">
            {stats.recent_requests.map(fr => (
              <li key={fr.id} className="recent-item">
                <span className="recent-title">{fr.title}</span>
                <span className={`recent-status ${fr.status}`}>
                  {fr.status.replace('_', ' ')}
                </span>
                <span className="recent-date">
                  {new Date(fr.created_at).toLocaleDateString()}
                </span>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}

function getStatusColor(status) {
  switch (status) {
    case 'open': return '#4caf50';
    case 'in_progress': return '#ff9800';
    case 'completed': return '#2196f3';
    case 'rejected': return '#f44336';
    default: return '#757575';
  }
}

export default Dashboard;
