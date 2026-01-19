import React from 'react';
import './KPICard.css';

const KPICard = ({ 
  title, 
  value, 
  unit = '', 
  status = 'normal', 
  trend = null,
  subtitle = null 
}) => {
  const getStatusClass = () => {
    switch (status) {
      case 'success':
        return 'kpi-card-success';
      case 'warning':
        return 'kpi-card-warning';
      case 'danger':
        return 'kpi-card-danger';
      default:
        return '';
    }
  };

  return (
    <div className={`kpi-card ${getStatusClass()}`}>
      <div className="kpi-header">
        <h3 className="kpi-title">{title}</h3>
        {trend && (
          <span className={`kpi-trend ${trend > 0 ? 'trend-up' : 'trend-down'}`}>
            {trend > 0 ? '↑' : '↓'} {Math.abs(trend)}%
          </span>
        )}
      </div>
      
      <div className="kpi-body">
        <div className="kpi-value">
          {value}
          {unit && <span className="kpi-unit">{unit}</span>}
        </div>
        {subtitle && <div className="kpi-subtitle">{subtitle}</div>}
      </div>
    </div>
  );
};

export default KPICard;
