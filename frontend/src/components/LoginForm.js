import React, { useState } from 'react';
import PropTypes from 'prop-types';
import axios from 'axios';
import './LoginForm.css';

const API_BASE_URL = 'http://localhost:5000/api';

function LoginForm({ onLogin }) {
  const [formData, setFormData] = useState({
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
    
    if (!formData.email.trim()) {
      alert('Email is required');
      return;
    }
    
    if (!formData.password.trim()) {
      alert('Password is required');
      return;
    }
    
    axios.post(`${API_BASE_URL}/auth/login`, formData, {
      withCredentials: true
    })
      .then(response => {
        onLogin(response.data);
        setFormData({ email: '', password: '' });
      })
      .catch(err => {
        console.error('Error logging in:', err);
        alert(err.response?.data?.error || 'Failed to login');
      });
  };

  return (
    <div className="login-form">
      <h2>Login</h2>
      <form onSubmit={handleSubmit}>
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
            placeholder="Enter password"
            required
          />
        </div>
        
        <button type="submit">Login</button>
      </form>
    </div>
  );
}

LoginForm.propTypes = {
  onLogin: PropTypes.func.isRequired
};

export default LoginForm;
