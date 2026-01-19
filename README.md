# 🏭 Operational ERP - Food Manufacturing

## V H Agro Foods Pvt Ltd

A comprehensive, production-ready ERP system for food manufacturing operations, built with Django REST Framework and React.

---

## 🎯 **Overview**

This ERP system manages the complete operational lifecycle of a food manufacturing company:

- ✅ **Inventory Management** (Raw materials, Finished goods, Batch tracking)
- ✅ **Production Planning** (Production orders, Yield calculation, Wastage tracking)
- ✅ **Quality Control** (QC inspections, Pass/Fail tracking, Failure reasons)
- ✅ **Dispatch Management** (FEFO batch selection, Customer orders)
- ✅ **Tally Integration** (Automated sync, Retry mechanism)
- ✅ **Real-time Dashboards** (CEO, Manager, Operations views)
- ✅ **Audit-ready Reports** (Inventory, Production, QC, Dispatch, Tally sync)

---

## 🚀 **Tech Stack**

### **Backend:**
- Django 4.2 + Django REST Framework
- PostgreSQL / SQLite
- JWT Authentication
- Celery (async tasks)
- Supabase (optional)

### **Frontend:**
- React 18 + Vite
- Tailwind CSS
- React Query
- Zustand (state management)
- Axios

---

## 📦 **Quick Start**

### **Prerequisites:**
- Python 3.9+
- Node.js 18+
- Git

### **1. Clone Repository:**

```bash
git clone https://github.com/techm4india/OperationalERP.git
cd OperationalERP
```

### **2. Backend Setup:**

```bash
cd backend
pip install -r requirements.txt
python manage.py migrate
python reset_passwords.py
python manage.py runserver
```

Backend runs on: **http://localhost:8000**

### **3. Frontend Setup:**

```bash
cd erp-frontend
npm install
npm run dev
```

Frontend runs on: **http://localhost:5173**

---

## 🔐 **Demo Credentials**

| Username | Password | Role |
|----------|----------|------|
| `admin` | `admin123` | System Administrator |
| `production` | `production123` | Production Manager |
| `store` | `store123` | Store Keeper |

---

## 🗄️ **Database Setup (Supabase)**

If using Supabase:

1. Create a project at [supabase.com](https://supabase.com)
2. Run SQL scripts in order:
   - `database/01_schema.sql`
   - `database/02_seed_data.sql`
   - `database/03_disable_rls_for_demo.sql`
3. Update `erp-frontend/.env`:

```env
VITE_SUPABASE_URL=your_supabase_url
VITE_SUPABASE_ANON_KEY=your_anon_key
```

---

## 📊 **Features**

### **Dashboard (Role-based)**
- Real-time KPI cards
- Color-coded status indicators (🟢 🟠 🔴)
- Production vs Wastage charts
- Expiry risk alerts

### **Inventory Management**
- Batch-wise stock tracking
- Expiry date monitoring
- Storage location management
- FEFO (First Expiry, First Out)

### **Production Management**
- Production order lifecycle
- Yield % calculation
- Wastage tracking
- BOM consumption

### **Quality Control**
- Pending QC inspections
- Pass/Fail workflow
- Failure reason tracking
- QC history per batch

### **Dispatch Management**
- Customer order management
- FEFO batch suggestions
- Approval workflow
- Dispatch tracking

### **Tally Sync**
- Queue-based sync
- Retry mechanism
- Error tracking
- Sync status monitoring

### **Reports (Audit-ready)**
- Inventory Report (Product/Batch/Expiry/Location)
- Production Report (Planned vs Actual, Wastage, Yield)
- Quality Report (Pass/Fail, Failure reasons)
- Dispatch Report (Product, Batch, Customer)
- Tally Sync Report (Pending/Failed/Success)

---

## 🔒 **Security**

- JWT-based authentication
- Role-based access control (RBAC)
- CORS protection
- Audit logging for all critical operations
- Soft deletes (no data loss)

---

## 🎨 **UI/UX**

- Beautiful, modern interface with Tailwind CSS
- Responsive design (mobile-friendly)
- Color-coded status indicators
- Smooth animations with Framer Motion
- Intuitive navigation
- Executive-first design

---

## 📚 **Documentation**

- [Phase 4 Complete Documentation](./PHASE4_COMPLETE.md)
- [Database Quick Start](./DATABASE_QUICK_START.md)
- [Frontend Setup](./erp-frontend/README.md)
- [Final Success Guide](./✅_FINAL_SUCCESS.md)

---

## 🌐 **Deployment**

### **Frontend (Vercel):**
See [VERCEL_DEPLOYMENT.md](./VERCEL_DEPLOYMENT.md) for detailed instructions.

### **Backend (Railway/Render):**
See [BACKEND_DEPLOYMENT.md](./BACKEND_DEPLOYMENT.md) for detailed instructions.

---

## 🤝 **Contributing**

This is a private ERP system for V H Agro Foods Pvt Ltd. For internal contributions, please contact the development team.

---

## 📞 **Support**

For issues, questions, or feature requests:
- Email: support@vhagro.com
- Internal: Contact IT Department

---

## 📄 **License**

© 2026 V H Agro Foods Pvt Ltd. All rights reserved.

**Proprietary and confidential.**

---

## 🎉 **Credits**

Built by the V H Agro Foods IT Team with ❤️

**Powered by Django, React, and Supabase**
