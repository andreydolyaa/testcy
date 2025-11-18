import React, { useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { useNavigate } from 'react-router-dom';
import { uploadLog, setUploadedFile } from '../redux/logSlice';
import LoadingSpinner from '../components/LoadingSpinner';

const UploadPage = () => {
  const [dragging, setDragging] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { loading, error } = useSelector((state) => state.log);

  const handleDragEnter = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragging(true);
  };

  const handleDragLeave = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragging(false);
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    e.stopPropagation();
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragging(false);

    const files = e.dataTransfer.files;
    if (files && files[0]) {
      handleFileSelect(files[0]);
    }
  };

  const handleFileInput = (e) => {
    const files = e.target.files;
    if (files && files[0]) {
      handleFileSelect(files[0]);
    }
  };

  const handleFileSelect = (file) => {
    if (!file.name.endsWith('.json')) {
      alert('Please select a JSON file');
      return;
    }
    setSelectedFile(file);
    dispatch(setUploadedFile(file));
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      alert('Please select a file first');
      return;
    }

    try {
      const result = await dispatch(uploadLog(selectedFile)).unwrap();
      if (result) {
        navigate('/results');
      }
    } catch (err) {
      console.error('Upload failed:', err);
    }
  };

  const formatFileSize = (bytes) => {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(2) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(2) + ' MB';
  };

  if (loading) {
    return (
      <div className="container">
        <LoadingSpinner message="Analyzing log file..." />
      </div>
    );
  }

  return (
    <div className="container">
      <div className="upload-container">
        <div className="card">
          <div className="card-header">
            <h2 className="card-title">Upload Log File</h2>
          </div>
          <div className="card-body">
            <div
              className={`upload-area ${dragging ? 'dragging' : ''}`}
              onDragEnter={handleDragEnter}
              onDragLeave={handleDragLeave}
              onDragOver={handleDragOver}
              onDrop={handleDrop}
              onClick={() => document.getElementById('file-input').click()}
            >
              <div className="upload-icon">📁</div>
              <div className="upload-text">
                Drop your JSON log file here or click to browse
              </div>
              <div className="upload-hint">
                Supports large JSON files with nested structures
              </div>
              <input
                id="file-input"
                type="file"
                accept=".json"
                onChange={handleFileInput}
                style={{ display: 'none' }}
              />
            </div>

            {selectedFile && (
              <div className="file-info">
                <div>
                  <strong>{selectedFile.name}</strong>
                  <small className="text-muted" style={{ marginLeft: '8px' }}>
                    {formatFileSize(selectedFile.size)}
                  </small>
                </div>
                <button
                  className="btn btn-primary"
                  onClick={handleUpload}
                  disabled={loading}
                >
                  Analyze Log
                </button>
              </div>
            )}

            {error && (
              <div className="card mt-3" style={{ borderLeft: '3px solid var(--error-color)' }}>
                <div className="card-body text-error">
                  <strong>Error:</strong> {error}
                </div>
              </div>
            )}
          </div>
        </div>

        <div className="card mt-4">
          <div className="card-header">
            <h3 className="card-title">How it works</h3>
          </div>
          <div className="card-body">
            <ol style={{ paddingLeft: '20px', lineHeight: '1.8' }}>
              <li>Upload your JSON log file (any size, any structure)</li>
              <li>Our analyzer automatically splits and parses the log</li>
              <li>Extracts key insights: errors, warnings, anomalies, metrics</li>
              <li>Generates a comprehensive summary of your log</li>
              <li>Download the processed, structured output</li>
            </ol>
          </div>
        </div>
      </div>
    </div>
  );
};

export default UploadPage;
