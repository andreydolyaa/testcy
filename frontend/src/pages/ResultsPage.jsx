import React from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { useNavigate } from 'react-router-dom';
import { downloadProcessedLog, resetLog } from '../redux/logSlice';
import LoadingSpinner from '../components/LoadingSpinner';
import StatCard from '../components/StatCard';
import LogEntry from '../components/LogEntry';

const ResultsPage = () => {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { analysis, loading, currentLog } = useSelector((state) => state.log);

  if (loading) {
    return (
      <div className="container">
        <LoadingSpinner />
      </div>
    );
  }

  if (!analysis) {
    return (
      <div className="container">
        <div className="card">
          <div className="card-body" style={{ textAlign: 'center', padding: '40px' }}>
            <h3 className="mb-3">No analysis results available</h3>
            <p className="text-muted mb-3">Upload a log file to get started</p>
            <button className="btn btn-primary" onClick={() => navigate('/')}>
              Upload Log
            </button>
          </div>
        </div>
      </div>
    );
  }

  const handleDownload = () => {
    if (currentLog) {
      dispatch(downloadProcessedLog(currentLog));
    }
  };

  const handleNewUpload = () => {
    dispatch(resetLog());
    navigate('/');
  };

  const stats = analysis.stats || {};
  const summary = analysis.summary || {};
  const segments = analysis.segments || [];

  return (
    <div className="container">
      <div className="action-bar">
        <h2>Analysis Results</h2>
        <div className="action-buttons">
          <button className="btn" onClick={handleNewUpload}>
            New Upload
          </button>
          <button className="btn btn-primary" onClick={handleDownload}>
            Download Processed Log
          </button>
        </div>
      </div>

      {/* Statistics */}
      <div className="stats-grid">
        <StatCard
          value={stats.total_entries || 0}
          label="Total Entries"
          color="var(--text-accent)"
        />
        <StatCard
          value={stats.error_count || 0}
          label="Errors"
          color="var(--error-color)"
        />
        <StatCard
          value={stats.warning_count || 0}
          label="Warnings"
          color="var(--warning-color)"
        />
        <StatCard
          value={stats.info_count || 0}
          label="Info"
          color="var(--info-color)"
        />
        <StatCard
          value={stats.unique_sources || 0}
          label="Unique Sources"
        />
        <StatCard
          value={stats.anomaly_count || 0}
          label="Anomalies"
          color="var(--warning-color)"
        />
      </div>

      {/* Summary Section */}
      {summary.overview && (
        <div className="summary-section">
          <h3>Overview</h3>
          <p>{summary.overview}</p>
        </div>
      )}

      {summary.key_findings && summary.key_findings.length > 0 && (
        <div className="summary-section">
          <h3>Key Findings</h3>
          <ul style={{ paddingLeft: '20px', lineHeight: '1.6' }}>
            {summary.key_findings.map((finding, idx) => (
              <li key={idx} className="mb-1">{finding}</li>
            ))}
          </ul>
        </div>
      )}

      {summary.anomalies && summary.anomalies.length > 0 && (
        <div className="summary-section" style={{ borderLeftColor: 'var(--warning-color)' }}>
          <h3>Notable Anomalies</h3>
          <ul style={{ paddingLeft: '20px', lineHeight: '1.6' }}>
            {summary.anomalies.map((anomaly, idx) => (
              <li key={idx} className="mb-1 text-warning">{anomaly}</li>
            ))}
          </ul>
        </div>
      )}

      {/* Log Segments Preview */}
      <div className="card">
        <div className="card-header">
          <h3 className="card-title">Log Segments</h3>
          <small className="text-muted">
            Showing {Math.min(10, segments.length)} of {segments.length} entries
          </small>
        </div>
        <div className="card-body">
          {segments.slice(0, 10).map((entry, idx) => (
            <LogEntry key={idx} entry={entry} index={idx} />
          ))}

          {segments.length > 10 && (
            <div style={{ textAlign: 'center', marginTop: '12px' }}>
              <button
                className="btn btn-primary"
                onClick={() => navigate('/insights')}
              >
                View All Entries ({segments.length})
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default ResultsPage;
