import React, { useState, useEffect, useRef, useCallback } from 'react';
import PropTypes from 'prop-types';
import axios from 'axios';
import CommentSection from './CommentSection';
import './FeatureRequestList.css';

const API_BASE_URL = 'http://localhost:5000/api';

function FeatureRequestList({ onVote, onUnvote, isAuthenticated }) {
  const [featureRequests, setFeatureRequests] = useState([]);
  const [voteCounts, setVoteCounts] = useState({});
  const [searchTerm, setSearchTerm] = useState('');
  const [filterStatus, setFilterStatus] = useState('');
  const [sortBy, setSortBy] = useState('created_at');
  const [sortOrder, setSortOrder] = useState('desc');
  const [page, setPage] = useState(1);
  const [hasMore, setHasMore] = useState(true);
  const [loading, setLoading] = useState(false);
  const [totalCount, setTotalCount] = useState(0);
  
  const observer = useRef();
  const lastElementRef = useCallback(node => {
    if (loading) return;
    if (observer.current) observer.current.disconnect();
    
    observer.current = new IntersectionObserver(entries => {
      if (entries[0].isIntersecting && hasMore) {
        setPage(prevPage => prevPage + 1);
      }
    }, { threshold: 0.1 });
    
    if (node) observer.current.observe(node);
  }, [loading, hasMore]);

  const fetchFeatureRequests = useCallback(async (pageNum = 1, reset = false) => {
    if (loading) return;
    setLoading(true);
    
    try {
      const params = new URLSearchParams();
      params.append('page', pageNum);
      params.append('per_page', 10);
      if (searchTerm) params.append('search', searchTerm);
      if (filterStatus) params.append('status', filterStatus);
      if (sortBy) params.append('sort_by', sortBy);
      if (sortOrder) params.append('sort_order', sortOrder);

      const response = await axios.get(`${API_BASE_URL}/feature-requests/?${params}`, {
        withCredentials: true
      });
      
      const { data, pagination } = response.data;
      
      if (reset) {
        setFeatureRequests(data);
        setPage(1);
      } else {
        setFeatureRequests(prev => [...prev, ...data]);
      }
      
      setHasMore(pagination.has_next);
      setTotalCount(pagination.total_count);
    } catch (error) {
      console.error('Error fetching feature requests:', error);
    } finally {
      setLoading(false);
    }
  }, [searchTerm, filterStatus, sortBy, sortOrder, loading]);

  useEffect(() => {
    fetchFeatureRequests(1, true);
  }, [searchTerm, filterStatus, sortBy, sortOrder]);

  useEffect(() => {
    if (page > 1) {
      fetchFeatureRequests(page, false);
    }
  }, [page]);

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

  const handleVote = async (frId) => {
    try {
      await onVote(frId);
      setVoteCounts(prev => ({
        ...prev,
        [frId]: (prev[frId] || 0) + 1
      }));
    } catch (error) {
      console.error('Vote failed:', error);
    }
  };

  const handleUnvote = async (frId) => {
    try {
      await onUnvote(frId);
      setVoteCounts(prev => ({
        ...prev,
        [frId]: Math.max((prev[frId] || 0) - 1, 0)
      }));
    } catch (error) {
      console.error('Unvote failed:', error);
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
      <h2>Feature Requests ({totalCount})</h2>
      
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
      
      {featureRequests.length === 0 && !loading ? (
        <p className="no-requests">No feature requests found.</p>
      ) : (
        <div className="requests-grid">
          {featureRequests.map((fr, index) => (
            <div 
              key={fr.id} 
              className="feature-card"
              ref={index === featureRequests.length - 1 ? lastElementRef : null}
            >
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
                {isAuthenticated ? (
                  <button 
                    className="vote-button"
                    onClick={() => handleVote(fr.id)}
                    onDoubleClick={() => handleUnvote(fr.id)}
                    title="Click to vote, double-click to unvote"
                  >
                    Vote
                  </button>
                ) : (
                  <button 
                    className="vote-button"
                    disabled
                    title="Login to vote"
                  >
                    Login to Vote
                  </button>
                )}
              </div>
              <small className="feature-date">
                Submitted by User {fr.user_id} on {new Date(fr.created_at).toLocaleDateString()}
              </small>
              <CommentSection 
                featureRequestId={fr.id}
                isAuthenticated={isAuthenticated}
              />
            </div>
          ))}
        </div>
      )}
      
      {loading && (
        <div className="loading-spinner">
          <p>Loading more feature requests...</p>
        </div>
      )}
      
      {!hasMore && featureRequests.length > 0 && (
        <p className="no-more-requests">No more feature requests to load.</p>
      )}
    </div>
  );
}

FeatureRequestList.propTypes = {
  onVote: PropTypes.func.isRequired,
  onUnvote: PropTypes.func.isRequired,
  isAuthenticated: PropTypes.bool.isRequired
};

export default FeatureRequestList;
