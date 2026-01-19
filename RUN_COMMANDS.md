# 🚀 **RUN COMMANDS - Copy & Paste**

## ✅ **STEP-BY-STEP GUIDE**

---

## 📋 **STEP 1: Start Backend (Django)**

Open a **new terminal** and run:

```bash
cd C:\final-repo\OperationalERP\backend
python manage.py runserver
```

**Expected Output:**
```
Starting development server at http://127.0.0.1:8000/
```

✅ Backend is now running on **http://localhost:8000**

---

## 📋 **STEP 2: Start Frontend (React)**

Open a **second terminal** (keep backend running) and run:

```bash
cd C:\final-repo\OperationalERP\erp-frontend
npm run dev
```

**Expected Output:**
```
VITE ready in XXX ms
➜  Local:   http://localhost:3002/
```

✅ Frontend is now running on **http://localhost:3002**

---

## 🌐 **STEP 3: Open in Browser**

Click or copy this URL:

### **👉 http://localhost:3002**

---

## 🔐 **STEP 4: Login**

On the login page, click any demo button:

- **Admin** (full access)
- **Production** (production module)
- **Store** (inventory module)

Then click **"Login"**

---

## ✅ **YOU'RE DONE!**

You should now see:
- ✅ Beautiful dashboard with 6 KPI cards
- ✅ Sidebar with navigation menu
- ✅ Color-coded status indicators
- ✅ All 8 screens accessible

---

## 🆘 **TROUBLESHOOTING**

### **Backend won't start?**

```bash
# Make sure you're in the backend folder
cd C:\final-repo\OperationalERP\backend

# Check if port 8000 is in use
# If yes, stop other processes using it

# Try starting again
python manage.py runserver
```

### **Frontend won't start?**

```bash
# Make sure you're in the erp-frontend folder
cd C:\final-repo\OperationalERP\erp-frontend

# If node_modules missing, install first
npm install

# Then start
npm run dev
```

### **Port already in use?**

If frontend says port is in use, it will automatically try the next port (3001, 3002, etc.)
Just use the URL shown in the terminal output.

---

## 🔄 **TO STOP THE APPLICATION**

Press `Ctrl + C` in both terminal windows (backend and frontend)

---

## 📱 **QUICK ACCESS**

| What | URL |
|------|-----|
| **Frontend (UI)** | http://localhost:3002 |
| **Backend (API)** | http://localhost:8000 |
| **Admin Panel** | http://localhost:8000/admin |
| **API Docs** | http://localhost:8000/api/docs |

---

## ✅ **READY TO USE!**

**🚀 Open: http://localhost:3002**
**🔐 Login: Click "Admin" → Click "Login"**
**🎉 Explore: All 8 screens!**
