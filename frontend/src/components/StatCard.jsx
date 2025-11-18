import React from 'react';

const StatCard = ({ value, label, color }) => {
  return (
    <div className="stat-card">
      <div className="stat-value" style={{ color: color || 'var(--text-primary)' }}>
        {value}
      </div>
      <div className="stat-label">{label}</div>
    </div>
  );
};

export default StatCard;
