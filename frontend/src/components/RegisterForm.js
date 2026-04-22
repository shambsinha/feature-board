import React, { useState } from 'react';
import PropTypes from 'prop-types';
import axios from 'axios';
import './RegisterForm.css';

const API_BASE_URL = 'http://localhost:5000/api';

function RegisterForm({ onRegister }) {
  const [formData, setFormData] = useState({
    username: '',
    email: '',
    password: ''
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
    
    if (formData.username.length < 3) {
      alert('Username must be at least 3 characters');
      return;
    }
    
    if (!formData.email.trim()) {
      alert('Email is required');
      return;
    }
    
    if (!formData.password.trim()) {
      alert('Password is required');
      return;
    }
    
    if (formData.password.length < 6) {
      alert('Password must be at least 6 characters');
      return;
    }
    
    axios.post(`${API_BASE_URL}/auth/register`, formData, {
      withCredentials: true
    })
      .then(response => {
        onRegister(response.data);
        setFormData({ username: '', email: '', password: '' });
      })
      .catch(err => {
        console.error('Error registering:', err);
        alert(err.response?.data?.error || 'Failed to register');
      });
  };

  return (
    <div className="register-form">
      <h2>Register</h2>
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label htmlFor="username">Username *</label>
          <input
            type="text"
            id="username"
            name="username"
            value={formData.username}
            onChange={handleChange}
            placeholder="Enter username (min 3 characters)"
            minLength={3}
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
            required
          />
        </div>
        
        <div className="form-group">
          <label htmlFor="password">Password *</label>
          <input
            type="password"
            id="password"
            name="password"
            value={formData.password}
            onChange={handleChange}
            placeholder="Enter password (min 6 characters)"
            minLength={6}
            maxLength={100}
            required
          />
        </div>
        
        <button type="submit">Register</button>
      </form>
    </div>
  );
}

RegisterForm.propTypes = {
  onRegister: PropTypes.func.isRequired
};

export default RegisterForm;
