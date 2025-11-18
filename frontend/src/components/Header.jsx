import React from 'react';
import { Link, useLocation } from 'react-router-dom';

const Header = () => {
  const location = useLocation();

  return (
    <div className="header">
      <div className="header-content">
        <h1>📊 Log Analyzer</h1>
        <nav className="nav">
          <Link
            to="/"
            className={`nav-link ${location.pathname === '/' ? 'active' : ''}`}
          >
            Upload
          </Link>
          <Link
            to="/results"
            className={`nav-link ${location.pathname === '/results' ? 'active' : ''}`}
          >
            Results
          </Link>
          <Link
            to="/insights"
            className={`nav-link ${location.pathname === '/insights' ? 'active' : ''}`}
          >
            Insights
          </Link>
        </nav>
      </div>
    </div>
  );
};

export default Header;
