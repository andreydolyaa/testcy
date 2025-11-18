import React, { useState } from 'react';
import { useSelector } from 'react-redux';
import { useNavigate } from 'react-router-dom';
import LogEntry from '../components/LogEntry';

const InsightsPage = () => {
  const navigate = useNavigate();
  const { analysis } = useSelector((state) => state.log);
  const [activeTab, setActiveTab] = useState('all');
  const [filters, setFilters] = useState({
    error: false,
    warning: false,
    info: false,
  });

  if (!analysis) {
    return (
      <div className="container">
        <div className="card">
          <div className="card-body" style={{ textAlign: 'center', padding: '40px' }}>
            <h3 className="mb-3">No insights available</h3>
            <p className="text-muted mb-3">Upload a log file to get started</p>
            <button className="btn btn-primary" onClick={() => navigate('/')}>
              Upload Log
            </button>
          </div>
        </div>
      </div>
    );
  }

  const segments = analysis.segments || [];
  const insights = analysis.insights || {};

  const toggleFilter = (filterName) => {
    setFilters((prev) => ({
      ...prev,
      [filterName]: !prev[filterName],
    }));
  };

  const getFilteredSegments = () => {
    let filtered = segments;

    if (activeTab === 'errors') {
      filtered = segments.filter((s) =>
        s.level?.toLowerCase().includes('error')
      );
    } else if (activeTab === 'warnings') {
      filtered = segments.filter((s) =>
        s.level?.toLowerCase().includes('warn')
      );
    } else if (activeTab === 'anomalies') {
      filtered = insights.anomalies || [];
    }

    // Apply additional filters
    if (filters.error || filters.warning || filters.info) {
      filtered = filtered.filter((s) => {
        const level = s.level?.toLowerCase() || '';
        if (filters.error && level.includes('error')) return true;
        if (filters.warning && level.includes('warn')) return true;
        if (filters.info && level.includes('info')) return true;
        return false;
      });
    }

    return filtered;
  };

  const filteredSegments = getFilteredSegments();

  return (
    <div className="container">
      <div className="action-bar">
        <h2>Detailed Insights</h2>
        <button className="btn" onClick={() => navigate('/results')}>
          Back to Results
        </button>
      </div>

      {/* Tabs */}
      <div className="tabs">
        <button
          className={`tab ${activeTab === 'all' ? 'active' : ''}`}
          onClick={() => setActiveTab('all')}
        >
          All ({segments.length})
        </button>
        <button
          className={`tab ${activeTab === 'errors' ? 'active' : ''}`}
          onClick={() => setActiveTab('errors')}
        >
          Errors
        </button>
        <button
          className={`tab ${activeTab === 'warnings' ? 'active' : ''}`}
          onClick={() => setActiveTab('warnings')}
        >
          Warnings
        </button>
        <button
          className={`tab ${activeTab === 'anomalies' ? 'active' : ''}`}
          onClick={() => setActiveTab('anomalies')}
        >
          Anomalies
        </button>
      </div>

      {/* Filters */}
      <div className="filters">
        <span style={{ fontSize: '11px', color: 'var(--text-secondary)' }}>
          Quick Filters:
        </span>
        <div
          className={`filter-chip ${filters.error ? 'active' : ''}`}
          onClick={() => toggleFilter('error')}
        >
          Errors
        </div>
        <div
          className={`filter-chip ${filters.warning ? 'active' : ''}`}
          onClick={() => toggleFilter('warning')}
        >
          Warnings
        </div>
        <div
          className={`filter-chip ${filters.info ? 'active' : ''}`}
          onClick={() => toggleFilter('info')}
        >
          Info
        </div>
      </div>

      {/* Extracted Insights */}
      {insights.errors && insights.errors.length > 0 && (
        <div className="card mb-3">
          <div className="card-header">
            <h3 className="card-title">Extracted Errors</h3>
          </div>
          <div className="card-body">
            <ul style={{ paddingLeft: '20px', lineHeight: '1.6' }}>
              {insights.errors.slice(0, 5).map((error, idx) => (
                <li key={idx} className="mb-1 text-error">
                  {typeof error === 'string' ? error : error.message || JSON.stringify(error)}
                </li>
              ))}
            </ul>
          </div>
        </div>
      )}

      {insights.metrics && Object.keys(insights.metrics).length > 0 && (
        <div className="card mb-3">
          <div className="card-header">
            <h3 className="card-title">Extracted Metrics</h3>
          </div>
          <div className="card-body">
            <div className="code-block">
              {JSON.stringify(insights.metrics, null, 2)}
            </div>
          </div>
        </div>
      )}

      {/* Log Segments */}
      <div className="card">
        <div className="card-header">
          <h3 className="card-title">
            Log Entries ({filteredSegments.length})
          </h3>
        </div>
        <div className="card-body">
          {filteredSegments.length === 0 ? (
            <div style={{ textAlign: 'center', padding: '20px', color: 'var(--text-secondary)' }}>
              No entries match the current filters
            </div>
          ) : (
            filteredSegments.map((entry, idx) => (
              <LogEntry key={idx} entry={entry} index={idx} />
            ))
          )}
        </div>
      </div>
    </div>
  );
};

export default InsightsPage;
