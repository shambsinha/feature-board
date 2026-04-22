import React, { useState } from 'react';
import PropTypes from 'prop-types';
import axios from 'axios';
import './UserForm.css';

const API_BASE_URL = 'http://localhost:5000/api';

function UserForm({ onUserCreated }) {
  const [formData, setFormData] = useState({
    username: '',
    email: ''
  });

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    
    if (!formData.username.trim()) {
      alert('Username is required');
      return;
    }
    
    if (!formData.email.trim()) {
      alert('Email is required');
      return;
    }
    
    axios.post(`${API_BASE_URL}/users/`, formData)
      .then(response => {
        onUserCreated(response.data);
        setFormData({ username: '', email: '' });
      })
      .catch(err => {
        console.error('Error creating user:', err);
        alert(err.response?.data?.error || 'Failed to create user');
      });
  };

  return (
    <div className="user-form">
      <h2>Create User</h2>
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label htmlFor="username">Username *</label>
          <input
            type="text"
            id="username"
            name="username"
            value={formData.username}
            onChange={handleChange}
            placeholder="Enter username"
            maxLength={50}
            required
          />
        </div>
        
        <div className="form-group">
          <label htmlFor="email">Email *</label>
          <input
            type="email"
            id="email"
            name="email"
            value={formData.email}
            onChange={handleChange}
            placeholder="Enter email"
            maxLength={100}
            required
          />
        </div>
        
        <button type="submit">Create User</button>
      </form>
    </div>
  );
}

UserForm.propTypes = {
  onUserCreated: PropTypes.func.isRequired
};

export default UserForm;
