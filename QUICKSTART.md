# Quick Start Guide

## Installation & Setup

### 1. Install Dependencies

```bash
npm install
```

This will install:
- React 18.2.0
- React DOM 18.2.0
- React Router DOM 6.20.0
- Vite 5.0.8 (build tool)

### 2. Start Development Server

```bash
npm run dev
```

The application will start at: **http://localhost:3000**

### 3. Build for Production

```bash
npm run build
```

Production files will be in the `dist/` directory.

---

## Project Structure

```
OperationalERP/
├── src/
│   ├── components/          # Reusable UI components
│   │   ├── Badge.jsx       # Status badges
│   │   ├── Button.jsx      # Button variants
│   │   ├── Card.jsx        # Content cards
│   │   ├── Form.jsx        # Form elements
│   │   ├── KPICard.jsx     # KPI metric cards
│   │   ├── Sidebar.jsx     # Navigation sidebar
│   │   ├── Table.jsx       # Data tables
│   │   ├── Topbar.jsx      # Top header bar
│   │   └── index.js        # Component exports
│   │
│   ├── pages/              # Page components
│   │   ├── Dashboard.jsx   # Main dashboard
│   │   └── ComponentShowcase.jsx  # Component demo
│   │
│   ├── styles/             # Global styles
│   │   ├── theme.css       # Design tokens
│   │   └── global.css      # Global styles
│   │
│   ├── App.jsx            # Root component
│   └── main.jsx           # Entry point
│
├── DESIGN_GUIDE.md        # Design system documentation
├── WIREFRAME.md           # Layout wireframes
├── README.md              # Project overview
└── QUICKSTART.md          # This file
```

---

## Using Components

### Import Components

```jsx
// Import individual components
import Button from './components/Button';
import KPICard from './components/KPICard';
import Table from './components/Table';

// Or import from index
import { Button, KPICard, Table } from './components';
```

### Example: Create a Simple Page

```jsx
import React from 'react';
import Sidebar from './components/Sidebar';
import Topbar from './components/Topbar';
import KPICard from './components/KPICard';
import './pages/Dashboard.css';

function MyPage() {
  return (
    <div className="layout">
      <Sidebar activeItem="dashboard" />
      
      <div className="main-content">
        <Topbar companyName="My Company" userRole="Manager" />
        
        <div className="content">
          <h1>My Page</h1>
          
          <div className="kpi-grid">
            <KPICard
              title="Total Sales"
              value="1,234"
              unit="units"
              status="success"
            />
          </div>
        </div>
      </div>
    </div>
  );
}

export default MyPage;
```

---

## Common Tasks

### 1. Add a New KPI Card

```jsx
<KPICard
  title="Stock Level"
  value="985"
  unit="kg"
  status="success"    // success, warning, danger, or omit
  trend={5}           // positive or negative number
  subtitle="All items"
/>
```

### 2. Create a Data Table

```jsx
const columns = [
  { key: 'name', label: 'Name' },
  { key: 'quantity', label: 'Quantity' },
  { 
    key: 'status', 
    label: 'Status',
    render: (value) => <Badge status="success">{value}</Badge>
  }
];

const data = [
  { name: 'Item 1', quantity: '100', status: 'In Stock' },
  { name: 'Item 2', quantity: '50', status: 'Low Stock' },
];

<Table columns={columns} data={data} searchable={true} />
```

### 3. Build a Form

```jsx
import { FormGroup, FormLabel, FormInput, FormSelect } from './components/Form';
import Button from './components/Button';

function MyForm() {
  const [name, setName] = useState('');
  
  return (
    <form>
      <FormGroup>
        <FormLabel htmlFor="name" required>Item Name</FormLabel>
        <FormInput
          id="name"
          value={name}
          onChange={(e) => setName(e.target.value)}
        />
      </FormGroup>
      
      <FormGroup>
        <FormLabel htmlFor="category">Category</FormLabel>
        <FormSelect
          id="category"
          options={[
            { value: 'raw', label: 'Raw Material' },
            { value: 'finished', label: 'Finished Product' }
          ]}
        />
      </FormGroup>
      
      <Button variant="primary" type="submit">Save</Button>
    </form>
  );
}
```

### 4. Use Status Badges

```jsx
<Badge status="success">In Stock</Badge>
<Badge status="warning">Low Stock</Badge>
<Badge status="danger">Out of Stock</Badge>
<Badge status="info">Processing</Badge>
```

### 5. Create Buttons

```jsx
<Button variant="primary">Save</Button>
<Button variant="secondary">Update</Button>
<Button variant="danger">Delete</Button>
<Button variant="outline">Cancel</Button>
<Button variant="primary" size="small">Small</Button>
<Button variant="primary" fullWidth>Full Width</Button>
<Button variant="primary" disabled>Disabled</Button>
```

---

## Design Tokens (CSS Variables)

Use design tokens for consistent styling:

```css
/* Colors */
.my-element {
  color: var(--color-primary);           /* #0A2540 */
  background: var(--color-secondary);    /* #2FBF71 */
  border-color: var(--color-border);     /* #E2E8F0 */
}

/* Typography */
.my-text {
  font-size: var(--font-size-lg);        /* 18px */
  font-weight: var(--font-weight-bold);  /* 700 */
}

/* Spacing */
.my-container {
  padding: var(--spacing-6);             /* 24px */
  margin-bottom: var(--spacing-8);       /* 32px */
}

/* Borders */
.my-card {
  border-radius: var(--border-radius-lg); /* 8px */
  box-shadow: var(--shadow-md);
}
```

---

## Customization

### Change Colors

Edit `src/styles/theme.css`:

```css
:root {
  --color-primary: #YOUR_COLOR;
  --color-secondary: #YOUR_COLOR;
  --color-accent: #YOUR_COLOR;
}
```

### Modify Spacing

Edit spacing units in `src/styles/theme.css`:

```css
:root {
  --spacing-4: 1rem;      /* Change base spacing */
  --spacing-6: 1.5rem;
}
```

### Update Typography

Change font in `index.html` (Google Fonts):

```html
<link href="https://fonts.googleapis.com/css2?family=YourFont:wght@400;600;700&display=swap" rel="stylesheet">
```

Then update in `src/styles/theme.css`:

```css
:root {
  --font-family-primary: 'YourFont', sans-serif;
}
```

---

## Viewing the Component Showcase

To see all components in action, modify `src/App.jsx`:

```jsx
import ComponentShowcase from './pages/ComponentShowcase';

function App() {
  return <ComponentShowcase />;
}
```

Then visit http://localhost:3000 to see all components demonstrated.

---

## Adding New Pages

### 1. Create page file

```jsx
// src/pages/Inventory.jsx
import React from 'react';
import Sidebar from '../components/Sidebar';
import Topbar from '../components/Topbar';
import '../pages/Dashboard.css';

function Inventory() {
  return (
    <div className="layout">
      <Sidebar activeItem="inventory" />
      <div className="main-content">
        <Topbar companyName="FreshFood Manufacturing" userRole="Manager" />
        <div className="content">
          <h1>Inventory</h1>
          {/* Your content */}
        </div>
      </div>
    </div>
  );
}

export default Inventory;
```

### 2. Add routing (optional)

Install React Router if needed, then update `src/App.jsx`:

```jsx
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Dashboard from './pages/Dashboard';
import Inventory from './pages/Inventory';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/inventory" element={<Inventory />} />
      </Routes>
    </BrowserRouter>
  );
}
```

---

## Browser Support

- Chrome/Edge (last 2 versions)
- Firefox (last 2 versions)
- Safari (last 2 versions)

---

## Troubleshooting

### Port 3000 already in use?

Change port in `vite.config.js`:

```js
export default defineConfig({
  server: {
    port: 3001,  // Change to any available port
  },
});
```

### Components not styling correctly?

Ensure CSS imports are in `src/main.jsx`:

```jsx
import './styles/theme.css';
import './styles/global.css';
```

### Fonts not loading?

Check `index.html` has Google Fonts link:

```html
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
```

---

## Next Steps

1. **Customize** colors and spacing in `theme.css`
2. **Add new pages** following the structure in `Dashboard.jsx`
3. **Create forms** using Form components
4. **Build tables** with Table component
5. **Add routing** with React Router for multi-page navigation
6. **Connect to API** for dynamic data

---

## Resources

- **Design Guide**: See `DESIGN_GUIDE.md` for detailed design system documentation
- **Wireframes**: See `WIREFRAME.md` for layout specifications
- **README**: See `README.md` for project overview

---

## Support

For questions about:
- **Components**: Check component files in `src/components/`
- **Styling**: Check `src/styles/theme.css` for all design tokens
- **Layout**: Check `WIREFRAME.md` for layout structure
- **Design**: Check `DESIGN_GUIDE.md` for design principles

---

## Development Tips

1. **Use the showcase page** (`ComponentShowcase.jsx`) to test components
2. **Refer to design tokens** instead of hardcoding values
3. **Follow the spacing system** (4px grid)
4. **Use semantic HTML** for accessibility
5. **Keep components simple** and focused
6. **Test on different screen sizes**

Happy coding! 🚀
