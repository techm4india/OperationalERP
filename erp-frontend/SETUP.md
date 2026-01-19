# 🚀 Quick Setup Guide

## Prerequisites

- **Node.js** 18+ (LTS recommended)
- **npm** or **yarn**
- Backend API running on `http://localhost:8000`

---

## Step 1: Install Dependencies

```bash
cd erp-frontend
npm install
```

---

## Step 2: Configure Environment

Create `.env` file (already created):

```bash
VITE_API_URL=http://localhost:8000/api/v1
```

---

## Step 3: Start Development Server

```bash
npm run dev
```

The app will open at **http://localhost:3000**

---

## Step 4: Login

Use these demo credentials:

| Role | Username | Password |
|------|----------|----------|
| **Admin** | `admin` | `admin123` |
| **Production** | `production` | `production123` |
| **Store** | `store` | `store123` |

---

## ✅ That's it!

You should now see the beautiful ERP interface.

---

## Troubleshooting

### Port 3000 already in use

Change port in `vite.config.js`:

```javascript
server: {
  port: 3001,  // Change this
}
```

### API connection error

1. Make sure backend is running on port 8000
2. Check `.env` file has correct API URL
3. Check browser console for CORS errors

### Dependencies installation failed

```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
```

---

## Build for Production

```bash
npm run build
# Output: dist/
```

---

**Need help?** Check `README.md` for full documentation.
