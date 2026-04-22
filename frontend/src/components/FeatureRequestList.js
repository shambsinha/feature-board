import React, { useState, useEffect } from 'react';
import PropTypes from 'prop-types';
import axios from 'axios';
import CommentSection from './CommentSection';
import './FeatureRequestList.css';

const API_BASE_URL = 'http://localhost:5000/api';

function FeatureRequestList({ featureRequests: initialFeatureRequests, onVote, currentUserId }) {
  const [featureRequests, setFeatureRequests] = useState(initialFeatureRequests);
  const [voteCounts, setVoteCounts] = useState({});
  const [searchTerm, setSearchTerm] = useState('');
  const [filterStatus, setFilterStatus] = useState('');
  const [sortBy, setSortBy] = useState('created_at');
  const [sortOrder, setSortOrder] = useState('desc');

  useEffect(() => {
    setFeatureRequests(initialFeatureRequests);
  }, [initialFeatureRequests]);

  useEffect(() => {
    fetchFilteredFeatureRequests();
  }, [searchTerm, filterStatus, sortBy, sortOrder]);

  const fetchFilteredFeatureRequests = async () => {
    try {
      const params = new URLSearchParams();
      if (searchTerm) params.append('search', searchTerm);
      if (filterStatus) params.append('status', filterStatus);
      if (sortBy) params.append('sort_by', sortBy);
      if (sortOrder) params.append('sort_order', sortOrder);

      const response = await axios.get(`${API_BASE_URL}/feature-requests/?${params}`, {
        withCredentials: true
      });
      setFeatureRequests(response.data);
    } catch (error) {
      console.error('Error fetching filtered feature requests:', error);
    }
  };

  useEffect(() => {
    const fetchVoteCounts = async () => {
      const counts = {};
      for (const fr of featureRequests) {
        try {
          const response = await axios.get(`${API_BASE_URL}/votes/feature/${fr.id}`);
          counts[fr.id] = response.data.length;
        } catch (error) {
          console.error(`Error fetching votes for feature ${fr.id}:`, error);
          counts[fr.id] = 0;
        }
      }
      setVoteCounts(counts);
    };
    
    if (featureRequests.length > 0) {
      fetchVoteCounts();
    }
  }, [featureRequests]);

  const handleVote = (frId) => {
    const userId = prompt('Enter your User ID to vote:');
    if (userId) {
      onVote(frId, parseInt(userId));
      setVoteCounts(prev => ({
        ...prev,
        [frId]: (prev[frId] || 0) + 1
      }));
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'open':
        return '#4caf50';
      case 'in_progress':
        return '#ff9800';
      case 'completed':
        return '#2196f3';
      case 'rejected':
        return '#f44336';
      default:
        return '#757575';
    }
  };

  return (
    <div className="feature-request-list">
      <h2>Feature Requests</h2>
      
      <div className="filters-container">
        <div className="filter-group">
          <input
            type="text"
            placeholder="Search feature requests..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="search-input"
          />
        </div>
        
        <div className="filter-group">
          <select
            value={filterStatus}
            onChange={(e) => setFilterStatus(e.target.value)}
            className="filter-select"
          >
            <option value="">All Statuses</option>
            <option value="open">Open</option>
            <option value="in_progress">In Progress</option>
            <option value="completed">Completed</option>
            <option value="rejected">Rejected</option>
          </select>
        </div>
        
        <div className="filter-group">
          <select
            value={sortBy}
            onChange={(e) => setSortBy(e.target.value)}
            className="filter-select"
          >
            <option value="created_at">Sort by Date</option>
            <option value="title">Sort by Title</option>
            <option value="status">Sort by Status</option>
          </select>
        </div>
        
        <div className="filter-group">
          <select
            value={sortOrder}
            onChange={(e) => setSortOrder(e.target.value)}
            className="filter-select"
          >
            <option value="desc">Descending</option>
            <option value="asc">Ascending</option>
          </select>
        </div>
      </div>
      
      {featureRequests.length === 0 ? (
        <p className="no-requests">No feature requests found.</p>
      ) : (
        <div className="requests-grid">
          {featureRequests.map(fr => (
            <div key={fr.id} className="feature-card">
              <div className="feature-header">
                <h3>{fr.title}</h3>
                <span 
                  className="status-badge"
                  style={{ backgroundColor: getStatusColor(fr.status) }}
                >
                  {fr.status.replace('_', ' ')}
                </span>
              </div>
              <p className="feature-description">{fr.description}</p>
              <div className="feature-footer">
                <span className="vote-count">
                  {voteCounts[fr.id] || 0} vote{(voteCounts[fr.id] || 0) !== 1 ? 's' : ''}
                </span>
                <button 
                  className="vote-button"
                  onClick={() => handleVote(fr.id)}
                >
                  Vote
                </button>
              </div>
              <small className="feature-date">
                Submitted by User {fr.user_id} on {new Date(fr.created_at).toLocaleDateString()}
              </small>
              <CommentSection 
                featureRequestId={fr.id}
                currentUserId={currentUserId}
              />
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

FeatureRequestList.propTypes = {
  featureRequests: PropTypes.arrayOf(
    PropTypes.shape({
      id: PropTypes.number.isRequired,
      title: PropTypes.string.isRequired,
      description: PropTypes.string.isRequired,
      status: PropTypes.string.isRequired,
      user_id: PropTypes.number.isRequired,
      created_at: PropTypes.string.isRequired
    })
  ).isRequired,
  onVote: PropTypes.func.isRequired,
  currentUserId: PropTypes.number.isRequired
};

export default FeatureRequestList;
