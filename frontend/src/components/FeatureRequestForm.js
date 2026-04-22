import React, { useState } from 'react';
import PropTypes from 'prop-types';
import './FeatureRequestForm.css';

function FeatureRequestForm({ onSubmit }) {
  const [formData, setFormData] = useState({
    title: '',
    description: ''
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
    
    if (!formData.title.trim()) {
      alert('Title is required');
      return;
    }
    
    if (!formData.description.trim()) {
      alert('Description is required');
      return;
    }
    
    onSubmit(formData);
    setFormData({
      title: '',
      description: ''
    });
  };

  return (
    <div className="feature-request-form">
      <h2>Submit New Feature Request</h2>
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label htmlFor="title">Title *</label>
          <input
            type="text"
            id="title"
            name="title"
            value={formData.title}
            onChange={handleChange}
            placeholder="Enter feature title"
            maxLength={200}
            required
          />
        </div>
        
        <div className="form-group">
          <label htmlFor="description">Description *</label>
          <textarea
            id="description"
            name="description"
            value={formData.description}
            onChange={handleChange}
            placeholder="Describe your feature request"
            maxLength={1000}
            rows={5}
            required
          />
        </div>
        
        <button type="submit">Submit Feature Request</button>
      </form>
    </div>
  );
}

FeatureRequestForm.propTypes = {
  onSubmit: PropTypes.func.isRequired
};

export default FeatureRequestForm;
