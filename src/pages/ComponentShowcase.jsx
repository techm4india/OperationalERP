import React, { useState } from 'react';
import Sidebar from '../components/Sidebar';
import Topbar from '../components/Topbar';
import KPICard from '../components/KPICard';
import Card from '../components/Card';
import Button from '../components/Button';
import Badge from '../components/Badge';
import { FormGroup, FormLabel, FormInput, FormSelect, FormTextarea } from '../components/Form';
import './Dashboard.css';

/**
 * Component Showcase Page
 * Demonstrates all available UI components in the design system
 */
const ComponentShowcase = () => {
  const [formData, setFormData] = useState({
    itemName: '',
    category: '',
    notes: ''
  });

  const handleInputChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  return (
    <div className="layout">
      <Sidebar activeItem="dashboard" />
      
      <div className="main-content">
        <Topbar companyName="Design System Showcase" userRole="UI Developer" />
        
        <div className="content">
          <div className="content-header">
            <div>
              <h1>Component Showcase</h1>
              <p className="text-secondary">All available UI components in the design system</p>
            </div>
          </div>

          {/* Typography */}
          <Card title="Typography">
            <h1>Heading 1 - Page Title (30px)</h1>
            <h2>Heading 2 - Section Header (24px)</h2>
            <h3>Heading 3 - Subsection (20px)</h3>
            <p style={{ fontSize: 'var(--font-size-base)' }}>
              Body text (16px) - This is the default text size used throughout the application. 
              It provides optimal readability for operational content.
            </p>
            <p style={{ fontSize: 'var(--font-size-sm)', color: 'var(--color-text-secondary)' }}>
              Small text (14px) - Used for secondary information and labels
            </p>
            <p style={{ fontSize: 'var(--font-size-xs)', color: 'var(--color-text-tertiary)' }}>
              Extra small text (12px) - Used for captions and metadata
            </p>
          </Card>

          {/* Colors */}
          <Card title="Color Palette">
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: 'var(--spacing-4)' }}>
              <div style={{ textAlign: 'center' }}>
                <div style={{ 
                  height: '80px', 
                  backgroundColor: 'var(--color-primary)', 
                  borderRadius: 'var(--border-radius-md)',
                  marginBottom: 'var(--spacing-2)'
                }}></div>
                <div style={{ fontSize: 'var(--font-size-sm)' }}>Primary<br/>#0A2540</div>
              </div>
              <div style={{ textAlign: 'center' }}>
                <div style={{ 
                  height: '80px', 
                  backgroundColor: 'var(--color-secondary)', 
                  borderRadius: 'var(--border-radius-md)',
                  marginBottom: 'var(--spacing-2)'
                }}></div>
                <div style={{ fontSize: 'var(--font-size-sm)' }}>Secondary<br/>#2FBF71</div>
              </div>
              <div style={{ textAlign: 'center' }}>
                <div style={{ 
                  height: '80px', 
                  backgroundColor: 'var(--color-accent)', 
                  borderRadius: 'var(--border-radius-md)',
                  marginBottom: 'var(--spacing-2)'
                }}></div>
                <div style={{ fontSize: 'var(--font-size-sm)' }}>Accent<br/>#F59E0B</div>
              </div>
              <div style={{ textAlign: 'center' }}>
                <div style={{ 
                  height: '80px', 
                  backgroundColor: 'var(--color-danger)', 
                  borderRadius: 'var(--border-radius-md)',
                  marginBottom: 'var(--spacing-2)'
                }}></div>
                <div style={{ fontSize: 'var(--font-size-sm)' }}>Danger<br/>#EF4444</div>
              </div>
            </div>
          </Card>

          {/* KPI Cards */}
          <Card title="KPI Cards">
            <div className="kpi-grid">
              <KPICard
                title="Normal Status"
                value="1,234"
                unit="units"
                subtitle="No status color"
              />
              <KPICard
                title="Success Status"
                value="985"
                unit="kg"
                status="success"
                trend={5}
                subtitle="Green left border"
              />
              <KPICard
                title="Warning Status"
                value="12"
                status="warning"
                subtitle="Orange left border"
              />
              <KPICard
                title="Danger Status"
                value="3"
                status="danger"
                trend={-8}
                subtitle="Red left border"
              />
            </div>
          </Card>

          {/* Buttons */}
          <Card title="Buttons">
            <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--spacing-6)' }}>
              <div>
                <h3 style={{ marginBottom: 'var(--spacing-3)' }}>Variants</h3>
                <div style={{ display: 'flex', gap: 'var(--spacing-3)', flexWrap: 'wrap' }}>
                  <Button variant="primary">Primary</Button>
                  <Button variant="secondary">Secondary</Button>
                  <Button variant="danger">Danger</Button>
                  <Button variant="outline">Outline</Button>
                  <Button variant="primary" disabled>Disabled</Button>
                </div>
              </div>

              <div>
                <h3 style={{ marginBottom: 'var(--spacing-3)' }}>Sizes</h3>
                <div style={{ display: 'flex', gap: 'var(--spacing-3)', alignItems: 'center', flexWrap: 'wrap' }}>
                  <Button size="small">Small</Button>
                  <Button size="medium">Medium</Button>
                  <Button size="large">Large</Button>
                </div>
              </div>

              <div>
                <h3 style={{ marginBottom: 'var(--spacing-3)' }}>Full Width</h3>
                <Button variant="primary" fullWidth>Full Width Button</Button>
              </div>
            </div>
          </Card>

          {/* Badges */}
          <Card title="Status Badges">
            <div style={{ display: 'flex', gap: 'var(--spacing-3)', flexWrap: 'wrap' }}>
              <Badge status="success">In Stock</Badge>
              <Badge status="warning">Low Stock</Badge>
              <Badge status="danger">Critical</Badge>
              <Badge status="info">In Progress</Badge>
              <Badge status="default">Pending</Badge>
            </div>
            <div style={{ marginTop: 'var(--spacing-4)', fontSize: 'var(--font-size-sm)', color: 'var(--color-text-secondary)' }}>
              <strong>Usage:</strong> Green = OK, Orange = Warning, Red = Critical
            </div>
          </Card>

          {/* Forms */}
          <Card title="Form Components">
            <form style={{ maxWidth: '600px' }}>
              <FormGroup>
                <FormLabel htmlFor="itemName" required>Item Name</FormLabel>
                <FormInput
                  id="itemName"
                  name="itemName"
                  placeholder="Enter item name"
                  value={formData.itemName}
                  onChange={handleInputChange}
                />
              </FormGroup>

              <FormGroup>
                <FormLabel htmlFor="category">Category</FormLabel>
                <FormSelect
                  id="category"
                  name="category"
                  value={formData.category}
                  onChange={handleInputChange}
                  options={[
                    { value: 'raw', label: 'Raw Material' },
                    { value: 'ingredient', label: 'Ingredient' },
                    { value: 'packaging', label: 'Packaging' },
                  ]}
                />
              </FormGroup>

              <FormGroup>
                <FormLabel htmlFor="notes">Notes</FormLabel>
                <FormTextarea
                  id="notes"
                  name="notes"
                  placeholder="Additional notes..."
                  value={formData.notes}
                  onChange={handleInputChange}
                  rows={3}
                />
              </FormGroup>

              <FormGroup error="This is an error message">
                <FormLabel htmlFor="errorExample">Input with Error</FormLabel>
                <FormInput
                  id="errorExample"
                  name="errorExample"
                  placeholder="This field has an error"
                  error={true}
                />
              </FormGroup>

              <div style={{ display: 'flex', gap: 'var(--spacing-3)' }}>
                <Button variant="primary" type="submit">Submit</Button>
                <Button variant="outline" type="button">Cancel</Button>
              </div>
            </form>
          </Card>

          {/* Spacing */}
          <Card title="Spacing System (4px Grid)">
            <div style={{ display: 'flex', flexDirection: 'column', gap: 'var(--spacing-4)' }}>
              {[
                { name: '1 unit', value: '4px', var: '--spacing-1' },
                { name: '2 units', value: '8px', var: '--spacing-2' },
                { name: '3 units', value: '12px', var: '--spacing-3' },
                { name: '4 units', value: '16px', var: '--spacing-4' },
                { name: '6 units', value: '24px', var: '--spacing-6' },
                { name: '8 units', value: '32px', var: '--spacing-8' },
              ].map(({ name, value, var: cssVar }) => (
                <div key={name} style={{ display: 'flex', alignItems: 'center', gap: 'var(--spacing-4)' }}>
                  <div style={{ width: '100px', fontSize: 'var(--font-size-sm)' }}>{name}</div>
                  <div style={{ 
                    width: `var(${cssVar})`, 
                    height: '24px', 
                    backgroundColor: 'var(--color-secondary)',
                    borderRadius: 'var(--border-radius-sm)'
                  }}></div>
                  <div style={{ fontSize: 'var(--font-size-sm)', color: 'var(--color-text-tertiary)' }}>
                    {value} ({cssVar})
                  </div>
                </div>
              ))}
            </div>
          </Card>
        </div>
      </div>
    </div>
  );
};

export default ComponentShowcase;
