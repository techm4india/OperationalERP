import React from 'react';
import './Badge.css';

const Badge = ({ children, status = 'default' }) => {
  const getStatusClass = () => {
    switch (status) {
      case 'success':
        return 'badge-success';
      case 'warning':
        return 'badge-warning';
      case 'danger':
        return 'badge-danger';
      case 'info':
        return 'badge-info';
      default:
        return 'badge-default';
    }
  };

  return (
    <span className={`badge ${getStatusClass()}`}>
      {children}
    </span>
  );
};

export default Badge;
