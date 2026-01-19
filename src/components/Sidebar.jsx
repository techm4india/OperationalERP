import React from 'react';
import './Sidebar.css';

const Sidebar = ({ activeItem = 'Dashboard' }) => {
  const menuItems = [
    { id: 'dashboard', label: 'Dashboard', icon: '📊' },
    { id: 'inventory', label: 'Inventory', icon: '📦' },
    { id: 'production', label: 'Production', icon: '🏭' },
    { id: 'quality', label: 'Quality', icon: '✓' },
    { id: 'reports', label: 'Reports', icon: '📄' },
  ];

  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <h2 className="sidebar-logo">FoodERP</h2>
        <p className="sidebar-subtitle">Operations</p>
      </div>
      
      <nav className="sidebar-nav">
        {menuItems.map((item) => (
          <a
            key={item.id}
            href={`#${item.id}`}
            className={`sidebar-item ${activeItem.toLowerCase() === item.id ? 'active' : ''}`}
          >
            <span className="sidebar-icon">{item.icon}</span>
            <span className="sidebar-label">{item.label}</span>
          </a>
        ))}
      </nav>
      
      <div className="sidebar-footer">
        <div className="sidebar-user">
          <div className="user-avatar">JD</div>
          <div className="user-info">
            <div className="user-name">John Doe</div>
            <div className="user-role">Plant Manager</div>
          </div>
        </div>
      </div>
    </aside>
  );
};

export default Sidebar;
