import React from 'react';

const LoadingSpinner = ({ message = 'Processing...' }) => {
  return (
    <div className="loading-container">
      <div className="spinner"></div>
      <span>{message}</span>
    </div>
  );
};

export default LoadingSpinner;
