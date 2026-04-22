import React, { useState, useEffect } from 'react';
import PropTypes from 'prop-types';
import axios from 'axios';
import './CommentSection.css';

const API_BASE_URL = 'http://localhost:5000/api';

function CommentSection({ featureRequestId, isAuthenticated }) {
  const [comments, setComments] = useState([]);
  const [newComment, setNewComment] = useState('');
  const [showComments, setShowComments] = useState(false);

  useEffect(() => {
    if (showComments) {
      fetchComments();
    }
  }, [showComments, featureRequestId]);

  const fetchComments = async () => {
    try {
      const response = await axios.get(
        `${API_BASE_URL}/comments/feature/${featureRequestId}`,
        { withCredentials: true }
      );
      setComments(response.data);
    } catch (error) {
      console.error('Error fetching comments:', error);
    }
  };

  const handleSubmitComment = async (e) => {
    e.preventDefault();
    if (!newComment.trim()) return;

    try {
      await axios.post(
        `${API_BASE_URL}/comments/`,
        {
          content: newComment,
          feature_request_id: featureRequestId
        },
        { withCredentials: true }
      );
      setNewComment('');
      fetchComments();
    } catch (error) {
      console.error('Error creating comment:', error);
      alert('Failed to add comment');
    }
  };

  return (
    <div className="comment-section">
      <button 
        className="toggle-comments-btn"
        onClick={() => setShowComments(!showComments)}
      >
        {showComments ? 'Hide Comments' : `Show Comments (${comments.length})`}
      </button>
      
      {showComments && (
        <div className="comments-container">
          <div className="comments-list">
            {comments.length === 0 ? (
              <p className="no-comments">No comments yet. Be the first to comment!</p>
            ) : (
              comments.map(comment => (
                <div key={comment.id} className="comment">
                  <div className="comment-header">
                    <span className="comment-author">{comment.username}</span>
                    <span className="comment-date">
                      {new Date(comment.created_at).toLocaleString()}
                    </span>
                  </div>
                  <p className="comment-content">{comment.content}</p>
                </div>
              ))
            )}
          </div>
          
          {isAuthenticated ? (
            <form className="comment-form" onSubmit={handleSubmitComment}>
              <textarea
                value={newComment}
                onChange={(e) => setNewComment(e.target.value)}
                placeholder="Add a comment..."
                maxLength={1000}
                rows={3}
              />
              <button type="submit">Post Comment</button>
            </form>
          ) : (
            <p className="login-prompt">Login to add comments</p>
          )}
        </div>
      )}
    </div>
  );
}

CommentSection.propTypes = {
  featureRequestId: PropTypes.number.isRequired,
  isAuthenticated: PropTypes.bool.isRequired
};

export default CommentSection;
