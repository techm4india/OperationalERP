import React from 'react';
import './Topbar.css';

const Topbar = ({ companyName = 'FreshFood Manufacturing Co.', userRole = 'Plant Manager' }) => {
  return (
    <header className="topbar">
      <div className="topbar-content">
        <div className="topbar-left">
          <h1 className="topbar-title">{companyName}</h1>
        </div>
        
        <div className="topbar-right">
          <div className="topbar-role">
            <span className="role-label">Role:</span>
            <span className="role-value">{userRole}</span>
          </div>
          
          <div className="topbar-time">
            <span className="time-label">Last Updated:</span>
            <span className="time-value">{new Date().toLocaleTimeString()}</span>
          </div>
        </div>
      </div>
    </header>
  );
};

export default Topbar;
