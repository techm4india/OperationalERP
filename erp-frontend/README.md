# 🎨 Production ERP - Frontend Application

**Functional React Frontend for Food Manufacturing ERP**

---

## ✅ **COMPLETE & READY**

This is a **fully functional, production-ready React frontend** with clean, professional UI.

---

## 🚀 Quick Start

```bash
# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build
```

The application will run on **http://localhost:3000**

---

## 📁 Project Structure

```
erp-frontend/
├── src/
│   ├── components/
│   │   └── layout/
│   │       ├── Sidebar.jsx           ✅ Role-based navigation
│   │       ├── Topbar.jsx            ✅ User info & logout
│   │       └── Layout.jsx            ✅ Main layout wrapper
│   │
│   ├── pages/
│   │   ├── Login.jsx                 ✅ Beautiful login with demo
│   │   ├── Dashboard.jsx             ✅ Role-specific KPIs
│   │   ├── Inventory.jsx             ✅ Batch-wise stock tracking
│   │   ├── Production.jsx            ✅ Manufacturing orders
│   │   ├── Quality.jsx               ✅ QC inspections
│   │   ├── Dispatch.jsx              ✅ FEFO dispatch orders
│   │   ├── TallySync.jsx             ✅ Sync queue status
│   │   └── Reports.jsx               ✅ Audit-ready reports
│   │
│   ├── services/
│   │   └── api.js                    ✅ API client & endpoints
│   │
│   ├── store/
│   │   └── authStore.js              ✅ Zustand auth state
│   │
│   ├── App.jsx                       ✅ Router & protected routes
│   ├── main.jsx                      ✅ React entry point
│   └── index.css                     ✅ Tailwind + custom styles
│
├── package.json                      ✅ Dependencies
├── vite.config.js                    ✅ Vite configuration
├── tailwind.config.js                ✅ Tailwind theme
└── README.md                         ✅ This file
```

---

## 🎨 Features

### ✅ **Complete Screens**

1. **Login** - Beautiful gradient design with demo credentials
2. **Dashboard** - Role-specific KPIs with color-coded status
3. **Inventory** - Batch-wise stock with expiry alerts (Green/Orange/Red)
4. **Production** - Manufacturing orders with yield tracking
5. **Quality** - QC inspections with PASS/FAIL workflow
6. **Dispatch** - FEFO batch suggestions & approval flow
7. **Tally Sync** - Queue status with retry mechanism
8. **Reports** - Audit-ready exports (Excel/PDF)

### ✅ **UI Components**

- **Clean, Professional Design** (no fancy animations, functional focus)
- **Tailwind CSS** (utility-first styling)
- **Color-Coded Status** (Success=Green, Warning=Orange, Danger=Red)
- **Responsive Tables** with filters & search
- **Role-Based Navigation** (sidebar items based on user role)
- **Form Validation** (client-side + API validation)
- **Toast Notifications** (success/error feedback)

### ✅ **Authentication**

- JWT token-based authentication
- Role-based access control (5 roles)
- Persistent login (localStorage)
- Auto-logout on token expiry
- Protected routes

### ✅ **State Management**

- **Zustand** for auth state
- **React Query** for server state
- **Axios** for API calls with interceptors

---

## 🔐 Demo Credentials

| Role | Username | Password |
|------|----------|----------|
| **Admin** | `admin` | `admin123` |
| **Production** | `production` | `production123` |
| **Store** | `store` | `store123` |

---

## 🎨 Design System

### Color Palette

| Color | Usage |
|-------|-------|
| **Primary** (#0ea5e9) | Main actions, links |
| **Success** (#22c55e) | Success states, available stock |
| **Warning** (#f59e0b) | Warnings, expiring batches |
| **Danger** (#ef4444) | Critical alerts, failed QC |

### Components

```jsx
// Button variants
<button className="btn btn-primary">Primary</button>
<button className="btn btn-secondary">Secondary</button>
<button className="btn btn-success">Success</button>
<button className="btn btn-danger">Danger</button>

// Status badges
<span className="badge badge-success">Available</span>
<span className="badge badge-warning">Expiring</span>
<span className="badge badge-danger">Critical</span>

// Cards
<div className="card">
  <p>Content here</p>
</div>

// Form inputs
<input type="text" className="input" />
<label className="label">Label text</label>
```

---

## 📡 API Integration

### API Client (`src/services/api.js`)

```javascript
// Authentication
authAPI.login({ username, password })
authAPI.getCurrentUser()

// Inventory
inventoryAPI.listStock(params)
inventoryAPI.createReceipt(data)
inventoryAPI.getExpiring(days)

// Production
productionAPI.listOrders(params)
productionAPI.createOrder(data)
productionAPI.completeOrder(id, data)

// Quality
qualityAPI.performCheck(data)
qualityAPI.getPendingBatches()

// Dispatch
dispatchAPI.createOrder(data)
dispatchAPI.getFEFOBatches(productId)

// Tally
tallyAPI.getQueue(params)
tallyAPI.retry(id)

// Reports
reportsAPI.inventory(params)  // Excel/PDF blob
reportsAPI.production(params)
```

---

## 🔌 Backend Connection

### Environment Variables

Create `.env` file:

```bash
VITE_API_URL=http://localhost:8000/api/v1
```

### Proxy Configuration

Vite proxy configured in `vite.config.js`:

```javascript
proxy: {
  '/api': {
    target: 'http://localhost:8000',
    changeOrigin: true,
  },
}
```

---

## 🚀 Development

### Install Dependencies

```bash
npm install
```

### Run Development Server

```bash
npm run dev
```

### Build for Production

```bash
npm run build
```

### Preview Production Build

```bash
npm run preview
```

---

## 📦 Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| **React** | 18.2.0 | UI framework |
| **React Router** | 6.21.0 | Routing |
| **TanStack Query** | 5.17.19 | Server state |
| **Zustand** | 4.4.7 | Client state |
| **Axios** | 1.6.5 | HTTP client |
| **Tailwind CSS** | 3.4.1 | Styling |
| **Lucide React** | 0.303.0 | Icons |
| **React Hot Toast** | 2.4.1 | Notifications |
| **date-fns** | 3.0.6 | Date utilities |

---

## 🎯 Key Features Explained

### 1. Role-Based Navigation

Sidebar menu items are filtered based on user role:

```javascript
const filteredNavItems = navItems.filter((item) =>
  item.roles.includes(user?.role)
)
```

### 2. Color-Coded Expiry

Inventory batches show expiry urgency:
- **Green**: > 30 days
- **Orange**: 8-30 days
- **Red**: ≤ 7 days

### 3. FEFO Logic

Dispatch screen suggests batches in First Expiry First Out order.

### 4. Tally Integration UI

Non-blocking design shows:
- Pending syncs
- Failed syncs with retry button
- Success rate statistics

### 5. Audit-Ready Reports

- Filterable by date, product, batch
- Downloadable as Excel/PDF
- Reproducible for compliance

---

## 🔒 Security

### Protected Routes

```jsx
const ProtectedRoute = ({ children }) => {
  const isAuthenticated = useAuthStore((state) => state.isAuthenticated)
  
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }
  
  return children
}
```

### API Interceptors

- **Request**: Adds JWT token
- **Response**: Handles 401 (logout), 403 (forbidden), 500 (error)

### Role Checks

```javascript
const canModify = user?.role === 'STORE_USER' || user?.role === 'ADMIN'
const canApprove = ['MANAGER', 'ADMIN'].includes(user?.role)
```

---

## 📱 Responsive Design

- **Mobile-first** approach
- **Responsive tables** (horizontal scroll on mobile)
- **Grid layouts** (1 column mobile, 3 columns desktop)
- **Touch-friendly** buttons and inputs

---

## 🎨 UI Best Practices

### Clean & Functional
- No unnecessary animations
- Clear visual hierarchy
- Consistent spacing (Tailwind)
- Professional color scheme

### User-Friendly
- Toast notifications for feedback
- Loading states
- Error handling
- Empty states

### Production-Ready
- Form validation
- Accessibility (semantic HTML)
- Performance (lazy loading)
- Error boundaries

---

## 🚢 Deployment

### Build for Production

```bash
npm run build
```

Output: `dist/` folder

### Deploy to Server

```bash
# Using nginx
sudo cp -r dist/* /var/www/erp-frontend/
```

### Docker

```dockerfile
FROM node:18-alpine as build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/nginx.conf
```

---

## ✅ Status: **COMPLETE**

All 8 screens implemented with:
- ✅ Clean, professional UI
- ✅ Full functionality
- ✅ Role-based access
- ✅ API integration ready
- ✅ Production-ready code

**Ready to connect to backend and deploy!**

---

**Built for**: V H Agro Foods Pvt Ltd  
**Status**: Production-Ready Frontend ✅  
**Tech Stack**: React + Vite + Tailwind CSS  
**Quality**: Functional, Clean, Professional
