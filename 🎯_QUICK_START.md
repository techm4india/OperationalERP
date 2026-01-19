# 🎯 **QUICK START - 3 WAYS TO RUN**

---

## ⚡ **METHOD 1: Double-Click Batch File (EASIEST)**

### **Just double-click this file:**
### **👉 `🚀_COMMANDS_TO_RUN.bat`**

This will:
1. ✅ Start backend automatically
2. ✅ Start frontend automatically
3. ✅ Open browser automatically

**Done! Your ERP is running!**

---

## 💻 **METHOD 2: Manual Commands (2 Terminals)**

### **Terminal 1 - Backend:**
```bash
cd C:\final-repo\OperationalERP\backend
python manage.py runserver
```

### **Terminal 2 - Frontend:**
```bash
cd C:\final-repo\OperationalERP\erp-frontend
npm run dev
```

### **Then open browser:**
http://localhost:3002

---

## 🔧 **METHOD 3: PowerShell One-Liner**

Copy and paste this into PowerShell:

```powershell
Start-Process cmd -ArgumentList "/k cd C:\final-repo\OperationalERP\backend && python manage.py runserver"; Start-Sleep -Seconds 5; Start-Process cmd -ArgumentList "/k cd C:\final-repo\OperationalERP\erp-frontend && npm run dev"; Start-Sleep -Seconds 5; Start-Process "http://localhost:3002"
```

---

## 🌐 **ACCESS URLS**

| What | URL |
|------|-----|
| **Frontend (Main UI)** | http://localhost:3002 |
| **Backend API** | http://localhost:8000 |
| **Admin Panel** | http://localhost:8000/admin |

---

## 🔐 **LOGIN**

Click any demo button on the login page:

- **Admin** → Full access
- **Production** → Production module
- **Store** → Inventory module

---

## ✅ **WHAT YOU'LL SEE**

1. **Beautiful Login Page** (gradient blue design)
2. **Dashboard** (6 KPI cards with colors)
3. **Inventory** (batch tracking with expiry alerts)
4. **Production** (manufacturing orders)
5. **Quality** (QC inspections)
6. **Dispatch** (FEFO batch suggestions)
7. **Tally Sync** (integration queue)
8. **Reports** (audit-ready exports)

---

## 🎨 **COLOR SYSTEM**

- 🟢 **Green** = Normal / Success
- 🟠 **Orange** = Warning / Expiring (8-30 days)
- 🔴 **Red** = Critical / Expiring (≤7 days)

---

## 🛑 **TO STOP**

Press `Ctrl + C` in both terminal windows

OR

Close the terminal windows

---

## 🆘 **TROUBLESHOOTING**

### **Backend won't start?**
```bash
cd C:\final-repo\OperationalERP\backend
python manage.py migrate
python manage.py runserver
```

### **Frontend won't start?**
```bash
cd C:\final-repo\OperationalERP\erp-frontend
npm install
npm run dev
```

### **Port already in use?**
Frontend will automatically try ports 3001, 3002, etc.
Use the URL shown in the terminal.

---

## ✅ **YOU'RE READY!**

**🚀 Easiest way: Double-click `🚀_COMMANDS_TO_RUN.bat`**

**🌐 Then go to: http://localhost:3002**

**🔐 Login: Click "Admin" → Click "Login"**

**🎉 Enjoy your ERP!**

---

**Built for**: V H Agro Foods Pvt Ltd  
**Status**: ✅ Complete & Ready  
**Quality**: 🌟 Production-Grade
