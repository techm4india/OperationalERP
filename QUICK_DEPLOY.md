# ⚡ **QUICK DEPLOY COMMANDS**

## 🔐 **Step 1: Fix GitHub Access**

### **Option A: Get Added as Collaborator (Ask Repository Owner)**

Repository owner must:
1. Go to https://github.com/techm4india/OperationalERP/settings/access
2. Click "Add people"
3. Add: `Maheshthanniru`

Then you can push:
```bash
cd C:\final-repo\OperationalERP
git push -u origin main
```

### **Option B: Use Personal Access Token**

1. Create token: https://github.com/settings/tokens
2. Generate new token (classic)
3. Select: `repo`, `workflow`
4. Copy token

```bash
cd C:\final-repo\OperationalERP
git push https://YOUR_USERNAME:YOUR_TOKEN@github.com/techm4india/OperationalERP.git main
```

---

## 🚀 **Step 2: Deploy Frontend to Vercel**

### **Quick Deploy:**

1. **Go to**: https://vercel.com
2. **Sign up** with GitHub
3. **Click** "Add New Project"
4. **Import** `techm4india/OperationalERP`
5. **Configure:**
   - **Framework**: Vite
   - **Root Directory**: `erp-frontend`
   - **Build Command**: `npm run build`
   - **Output Directory**: `dist`

6. **Environment Variables:**
   ```
   VITE_API_URL=http://localhost:8000/api/v1
   VITE_SUPABASE_URL=https://biuwvwxatoyjjesitczy.supabase.co
   VITE_SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImJpdXd2d3hhdG95amplc2l0Y3p5Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3Njg3OTEwOTUsImV4cCI6MjA4NDM2NzA5NX0.lSvbOlZPIWU93kKg6USjWQhPWXbrQf0lI-4BCFFEG2Y
   ```

7. **Deploy!** ✅

---

## 🔧 **Step 3: Deploy Backend (Optional - Railway)**

### **Quick Deploy:**

1. **Go to**: https://railway.app
2. **Sign up** with GitHub
3. **New Project** → "Deploy from GitHub repo"
4. **Select** `OperationalERP`
5. **Select** `backend` directory
6. **Environment Variables:**
   ```
   DEBUG=False
   SECRET_KEY=your-long-random-secret-key
   ALLOWED_HOSTS=.railway.app,.vercel.app
   ```
7. **Deploy!** ✅

---

## ✅ **Step 4: Update Frontend with Backend URL**

After backend deploys:

1. **Copy** your Railway URL (e.g., `https://operational-erp-production.up.railway.app`)
2. **In Vercel**, update environment variable:
   ```
   VITE_API_URL=https://your-railway-url.railway.app/api/v1
   ```
3. **Redeploy** Vercel

---

## 🎯 **RESULT**

**Frontend URL**: `https://operational-erp.vercel.app`
**Backend URL**: `https://operational-erp.railway.app`
**Login**: `admin` / `admin123`

---

## 📝 **CURRENT STATUS**

✅ Code committed locally
❌ Waiting for GitHub push permission
⏳ Ready to deploy to Vercel
⏳ Ready to deploy backend

---

## 🆘 **NEED HELP?**

Contact repository owner to:
1. Add you as collaborator
2. Or provide personal access token
3. Or deploy from their account

**Full guide**: See `🚀_DEPLOYMENT_GUIDE.md`
