import React, { useState } from 'react';

const LogEntry = ({ entry, index }) => {
  const [expanded, setExpanded] = useState(false);

  const getBadgeClass = (level) => {
    const levelLower = level?.toLowerCase() || '';
    if (levelLower.includes('error')) return 'badge-error';
    if (levelLower.includes('warn')) return 'badge-warning';
    if (levelLower.includes('info')) return 'badge-info';
    return 'badge-success';
  };

  const renderValue = (value) => {
    if (typeof value === 'object' && value !== null) {
      return JSON.stringify(value, null, 2);
    }
    return String(value);
  };

  return (
    <div className="log-entry">
      <div className="log-entry-header">
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <small>Entry #{index + 1}</small>
          {entry.level && (
            <span className={`log-entry-badge ${getBadgeClass(entry.level)}`}>
              {entry.level}
            </span>
          )}
          {entry.timestamp && (
            <small className="text-muted">{entry.timestamp}</small>
          )}
        </div>
        <button
          className="btn"
          onClick={() => setExpanded(!expanded)}
          style={{ padding: '2px 6px', fontSize: '10px' }}
        >
          {expanded ? 'Collapse' : 'Expand'}
        </button>
      </div>

      {expanded ? (
        <div className="code-block">
          {renderValue(entry)}
        </div>
      ) : (
        <div style={{ fontSize: '11px', color: 'var(--text-secondary)' }}>
          {entry.message || entry.msg || 'No message'}
        </div>
      )}
    </div>
  );
};

export default LogEntry;
