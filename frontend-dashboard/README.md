# 🎨 Operational ERP - Phase 4 Dashboard

**Stunning Real-Time Dashboard for Food Manufacturing Operations**

A beautiful, colorful, and professional React dashboard that transforms operational data into executive-friendly insights.

---

## ✨ Features

### 📊 Role-Based Dashboards
- **CEO Dashboard**: 30-second operational overview with risk indicators
- **Operations Dashboard**: Production control & efficiency monitoring
- **Store Dashboard**: Inventory management & expiry tracking

### 📈 Real-Time Analytics
- Live KPI cards with auto-refresh (30 seconds)
- Beautiful animated charts (Production vs Wastage, Stock by Category)
- Color-coded risk indicators (Green/Orange/Red)

### 🔔 Alert System
- Expiry alerts (7/15/30 days)
- QC failure notifications
- Tally sync status monitoring
- Non-spammy, acknowledgeable alerts

### 📄 Audit-Ready Reports
- Inventory Report (Product/Batch/Location/Expiry views)
- Production Report (Planned vs Actual, Wastage, Yield %)
- Quality Report (Pass/Fail summary, QC history)
- Dispatch Report (Sales movements)
- Tally Sync Report (Pending/Success/Failed)
- Downloadable as PDF/Excel

### 🎨 Beautiful UI
- Professional gradient designs
- Smooth animations with Framer Motion
- Tailwind CSS styling
- Responsive across devices
- Custom color palette matching brand identity

---

## 🚀 Quick Start

### Prerequisites
- Node.js 18+ and npm
- Django backend running on http://localhost:8000

### Installation

```bash
# Navigate to frontend directory
cd frontend-dashboard

# Install dependencies
npm install

# Create .env file
echo "VITE_API_URL=http://localhost:8000/api" > .env

# Start development server
npm run dev
```

The dashboard will open at **http://localhost:3001**

---

## 🔐 Demo Login Credentials

Click the demo buttons on login page:

- **CEO**: `admin / admin123`
- **Operations**: `production / production123`
- **Store**: `store / store123`

---

## 📁 Project Structure

```
frontend-dashboard/
├── src/
│   ├── api/
│   │   └── client.js              # API client & endpoint definitions
│   ├── components/
│   │   ├── KPICard.jsx            # Animated KPI cards
│   │   ├── charts/
│   │   │   ├── ProductionVsWastageChart.jsx
│   │   │   └── StockByCategoryChart.jsx
│   │   └── tables/
│   │       ├── ExpiringBatchesTable.jsx
│   │       ├── LatestProductionTable.jsx
│   │       └── QCFailuresTable.jsx
│   ├── layouts/
│   │   └── DashboardLayout.jsx    # Main layout with sidebar
│   ├── pages/
│   │   ├── dashboards/
│   │   │   ├── CEODashboard.jsx
│   │   │   ├── OperationsDashboard.jsx
│   │   │   └── StoreDashboard.jsx
│   │   ├── reports/
│   │   │   ├── InventoryReport.jsx
│   │   │   ├── ProductionReport.jsx
│   │   │   ├── QualityReport.jsx
│   │   │   ├── DispatchReport.jsx
│   │   │   └── TallySyncReport.jsx
│   │   ├── AlertsPage.jsx
│   │   └── LoginPage.jsx
│   ├── store/
│   │   └── authStore.js           # Zustand auth store
│   ├── utils/
│   │   └── cn.js                  # Tailwind class merger
│   ├── App.jsx                    # Main app with routing
│   ├── main.jsx                   # React entry point
│   └── index.css                  # Global styles
├── public/
├── index.html
├── package.json
├── vite.config.js
├── tailwind.config.js
└── README.md
```

---

## 🎨 Tech Stack

| Technology | Purpose |
|-----------|---------|
| **React 18** | UI framework |
| **Vite** | Fast build tool |
| **Tailwind CSS** | Utility-first styling |
| **Framer Motion** | Smooth animations |
| **React Router** | Client-side routing |
| **TanStack Query** | Data fetching & caching |
| **Recharts** | Charts & visualizations |
| **Zustand** | State management |
| **Axios** | HTTP client |
| **date-fns** | Date utilities |
| **Lucide React** | Beautiful icons |

---

## 🔌 API Integration

The dashboard connects to Django REST backend via `src/api/client.js`.

### Key Endpoints Used:

```javascript
// Dashboard KPIs
GET /api/workflows/dashboard/ceo-kpis/
GET /api/workflows/dashboard/operations-kpis/
GET /api/workflows/dashboard/store-kpis/
GET /api/workflows/dashboard/production-wastage/?days=7
GET /api/workflows/dashboard/stock-by-category/

// Inventory
GET /api/inventory/stock/
GET /api/inventory/stock/expiring_soon/?days=30
GET /api/inventory/stock/stock_summary/

// Production
GET /api/production/orders/
GET /api/production/orders/in_progress/
GET /api/production/finished-goods/

// Quality
GET /api/quality/checks/
GET /api/quality/checks/pass_rate/?days=30

// Workflows
GET /api/workflows/tally-sync/statistics/
GET /api/workflows/tally-sync/
```

---

## 🎨 Design System

### Color Palette

| Color | Hex | Usage |
|-------|-----|-------|
| **Primary (Navy Blue)** | `#0A2540` | Trust, leadership, executive actions |
| **Secondary (Fresh Green)** | `#2FBF71` | Success, operations, growth |
| **Accent (Warm Orange)** | `#F59E0B` | Warnings, attention, actions |
| **Danger (Red)** | `#EF4444` | Critical alerts, failures |

### Typography
- **Headings**: Inter Bold
- **Body**: Inter Regular
- **Monospace**: System mono (for batch numbers, IDs)

### Components
- **KPI Cards**: Gradient backgrounds, animated counters, trend indicators
- **Charts**: Gradient fills, custom tooltips, responsive
- **Tables**: Hover effects, color-coded status badges
- **Alerts**: Animated pulse for critical items
- **Sidebar**: Collapsible, active state indicators

---

## 🔒 Authentication & Authorization

- JWT token-based authentication
- Token stored in localStorage (via Zustand persist)
- Auto-logout on 401 responses
- Role-based UI visibility:
  - CEO/MANAGER/ADMIN: Full access
  - PRODUCTION_USER: Operations dashboard
  - STORE_USER: Store dashboard
  - QC_USER: Quality views

---

## 📊 Dashboard Features Breakdown

### CEO Dashboard
- **Purpose**: Answer "What's happening now, where's the risk?" in 30 seconds
- **KPIs**: Stock levels, expiring batches, production output, QC failures, Tally sync status
- **Charts**: Production vs Wastage (7 days), Stock by Category (pie chart)
- **Tables**: Top 10 expiring batches, latest production, QC failures
- **Auto-refresh**: Every 30 seconds

### Operations Dashboard
- **Purpose**: Production control & efficiency
- **KPIs**: In-progress orders, completed today, average yield, material alerts
- **Tables**: Active production orders with progress bars
- **Charts**: Raw material status, yield performance by product

### Store Dashboard
- **Purpose**: Inventory management & FEFO dispatch planning
- **KPIs**: Total stock, expiring (7/15/30 days)
- **Tables**: Batch-wise inventory with urgency indicators
- **Features**: Stock by storage location cards, FEFO-sorted dispatch suggestions

---

## 📈 Reports Module

All reports are:
- **Filterable** by date range, product, batch
- **Searchable** by text
- **Downloadable** as PDF or Excel (manager/admin only)
- **Audit-ready** with timestamp and record count
- **Reproducible** for compliance

---

## 🔔 Alert System

### Alert Types:
1. **Critical**: Expiry ≤7 days, QC failures, contamination
2. **Warning**: Expiry 8-15 days, low stock, Tally sync failures
3. **Info**: Expiry 16-30 days, general notifications

### Features:
- Visual severity indicators (red/orange/blue)
- Acknowledgeable (logged)
- Stored history (no auto-dismiss)
- Filterable by severity
- Real-time pulse animation for critical items

---

## 🚢 Deployment

### Build for Production

```bash
npm run build
```

Outputs to `dist/` folder.

### Deploy to Server

```bash
# Using nginx
sudo cp -r dist/* /var/www/erp-dashboard/
```

### Environment Variables

Create `.env.production`:

```
VITE_API_URL=https://your-backend-domain.com/api
```

---

## 🧪 Development

### Run Development Server
```bash
npm run dev
```

### Preview Production Build
```bash
npm run preview
```

### Code Structure Guidelines
- **Components**: Reusable, prop-driven
- **Pages**: Route-level components
- **API**: Centralized in `api/client.js`
- **Styles**: Tailwind utility classes, custom CSS in `index.css`
- **State**: Zustand for auth, React Query for server state

---

## 🎯 Performance Optimizations

- **React Query caching**: 30-second stale time for dashboards
- **Auto-refetch**: Real-time data without manual refresh
- **Code splitting**: Route-based lazy loading (can be added)
- **Image optimization**: (not applicable for data-heavy dashboards)
- **Pagination**: Implemented in tables where needed

---

## 🐛 Troubleshooting

### Backend Connection Issues
**Problem**: Dashboard shows "Network error"  
**Solution**: Ensure Django backend is running on `http://localhost:8000`

```bash
cd backend
python manage.py runserver
```

### Authentication Errors
**Problem**: "Session expired" message  
**Solution**: Backend auth endpoints must be configured. Check:
- `backend/core/` has authentication views
- JWT tokens properly issued

### Missing Data
**Problem**: Empty tables/charts  
**Solution**: Seed database with demo data (refer to backend README)

---

## 📚 Additional Resources

- [React Documentation](https://react.dev)
- [Tailwind CSS](https://tailwindcss.com)
- [Framer Motion](https://www.framer.com/motion/)
- [TanStack Query](https://tanstack.com/query)
- [Recharts](https://recharts.org)

---

## 🤝 Contributing

This is a professional ERP project. Follow these guidelines:
- Write clean, commented code
- Use TypeScript for type safety (can be migrated)
- Follow component structure conventions
- Test all role-based access scenarios

---

## 📄 License

Proprietary - V H Agro Foods Pvt Ltd

---

## 👨‍💻 Credits

**Phase 4 Dashboard** built as part of Operational ERP MVP  
Architecture: Senior ERP Product Team  
Design: Executive-friendly, factory-real UI/UX

---

**Built with ❤️ for food manufacturing excellence**
