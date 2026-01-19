import React from 'react';
import Sidebar from '../components/Sidebar';
import Topbar from '../components/Topbar';
import KPICard from '../components/KPICard';
import Card from '../components/Card';
import Table from '../components/Table';
import Button from '../components/Button';
import Badge from '../components/Badge';
import './Dashboard.css';

const Dashboard = () => {
  // Sample data for inventory table
  const inventoryColumns = [
    { key: 'item', label: 'Item Name' },
    { key: 'category', label: 'Category' },
    { key: 'quantity', label: 'Quantity' },
    { 
      key: 'status', 
      label: 'Status',
      render: (value) => {
        let status = 'success';
        if (value === 'Low Stock') status = 'warning';
        if (value === 'Critical') status = 'danger';
        return <Badge status={status}>{value}</Badge>;
      }
    },
    { key: 'expiry', label: 'Expiry Date' },
  ];

  const inventoryData = [
    { item: 'Wheat Flour', category: 'Raw Material', quantity: '450 kg', status: 'In Stock', expiry: '2026-06-15' },
    { item: 'Sugar', category: 'Raw Material', quantity: '120 kg', status: 'Low Stock', expiry: '2026-12-20' },
    { item: 'Milk Powder', category: 'Raw Material', quantity: '25 kg', status: 'Critical', expiry: '2026-02-10' },
    { item: 'Chocolate Chips', category: 'Ingredient', quantity: '380 kg', status: 'In Stock', expiry: '2026-08-30' },
    { item: 'Vanilla Extract', category: 'Ingredient', quantity: '15 L', status: 'Low Stock', expiry: '2026-05-22' },
  ];

  // Sample data for production table
  const productionColumns = [
    { key: 'batch', label: 'Batch ID' },
    { key: 'product', label: 'Product' },
    { key: 'quantity', label: 'Quantity' },
    { 
      key: 'status', 
      label: 'Status',
      render: (value) => {
        let status = 'info';
        if (value === 'Completed') status = 'success';
        if (value === 'Delayed') status = 'warning';
        return <Badge status={status}>{value}</Badge>;
      }
    },
    { key: 'startTime', label: 'Start Time' },
  ];

  const productionData = [
    { batch: 'B-2026-001', product: 'Whole Wheat Bread', quantity: '500 units', status: 'In Progress', startTime: '08:00 AM' },
    { batch: 'B-2026-002', product: 'Chocolate Cookies', quantity: '1200 units', status: 'Completed', startTime: '06:30 AM' },
    { batch: 'B-2026-003', product: 'Vanilla Cake', quantity: '80 units', status: 'Delayed', startTime: '09:15 AM' },
  ];

  return (
    <div className="layout">
      <Sidebar activeItem="dashboard" />
      
      <div className="main-content">
        <Topbar companyName="FreshFood Manufacturing Co." userRole="Plant Manager" />
        
        <div className="content">
          <div className="content-header">
            <div>
              <h1>Dashboard</h1>
              <p className="text-secondary">Welcome back! Here's what's happening today.</p>
            </div>
            <Button variant="primary">Generate Report</Button>
          </div>

          {/* KPI Cards Section */}
          <div className="kpi-grid">
            <KPICard
              title="Total Stock"
              value="985"
              unit="kg"
              status="success"
              trend={5}
              subtitle="All raw materials"
            />
            <KPICard
              title="Expiry Alerts"
              value="3"
              status="warning"
              subtitle="Items expiring in 30 days"
            />
            <KPICard
              title="Today's Production"
              value="1,780"
              unit="units"
              status="success"
              trend={12}
              subtitle="Across all lines"
            />
            <KPICard
              title="Quality Issues"
              value="2"
              status="danger"
              subtitle="Requires attention"
            />
          </div>

          {/* Inventory Table */}
          <Card 
            title="Inventory Overview" 
            actions={<Button variant="outline" size="small">View All</Button>}
          >
            <Table 
              columns={inventoryColumns} 
              data={inventoryData}
              searchable={true}
            />
          </Card>

          {/* Production Table */}
          <Card 
            title="Today's Production Schedule"
            actions={<Button variant="outline" size="small">Manage Schedule</Button>}
          >
            <Table 
              columns={productionColumns} 
              data={productionData}
              searchable={true}
            />
          </Card>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
