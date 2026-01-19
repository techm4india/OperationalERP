# 🚀 Deploy to Vercel - Frontend

## 📋 **Prerequisites**

1. ✅ GitHub repository: https://github.com/techm4india/OperationalERP.git
2. ✅ Vercel account (sign up at [vercel.com](https://vercel.com))
3. ✅ Backend deployed (Railway, Render, or other)

---

## 🔧 **Step 1: Prepare Frontend for Production**

### **1.1 Update Environment Variables**

Create `erp-frontend/.env.production`:

```env
VITE_API_URL=https://your-backend-url.railway.app/api/v1
VITE_SUPABASE_URL=https://biuwvwxatoyjjesitczy.supabase.co
VITE_SUPABASE_ANON_KEY=your_supabase_anon_key
```

### **1.2 Update Base URL in API Service**

Edit `erp-frontend/src/services/api.js`:

```javascript
const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'https://your-backend-url.railway.app/api/v1',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})
```

---

## 🌐 **Step 2: Deploy to Vercel**

### **Option A: Deploy via Vercel Dashboard (Recommended)**

1. **Go to** [vercel.com](https://vercel.com) and sign in
2. **Click** "Add New Project"
3. **Import** your GitHub repository:
   - Repository: `techm4india/OperationalERP`
4. **Configure Project:**
   - **Framework Preset**: Vite
   - **Root Directory**: `erp-frontend`
   - **Build Command**: `npm run build`
   - **Output Directory**: `dist`
5. **Add Environment Variables:**
   - `VITE_API_URL` → Your backend URL
   - `VITE_SUPABASE_URL` → Your Supabase URL
   - `VITE_SUPABASE_ANON_KEY` → Your Supabase key
6. **Click** "Deploy"

### **Option B: Deploy via Vercel CLI**

```bash
# Install Vercel CLI
npm install -g vercel

# Navigate to frontend
cd erp-frontend

# Deploy
vercel

# Follow prompts:
# - Link to existing project? No
# - Project name: operational-erp
# - Root directory: ./
# - Build settings: default
# - Deploy? Yes

# Set environment variables
vercel env add VITE_API_URL
vercel env add VITE_SUPABASE_URL
vercel env add VITE_SUPABASE_ANON_KEY

# Deploy to production
vercel --prod
```

---

## 🔗 **Step 3: Configure Backend CORS**

Update `backend/config/settings.py`:

```python
CORS_ALLOWED_ORIGINS = [
    'http://localhost:3000',
    'http://localhost:3006',
    'http://localhost:3007',
    'https://your-app.vercel.app',  # Add your Vercel URL
]
```

---

## ✅ **Step 4: Verify Deployment**

1. **Visit your Vercel URL**: `https://your-app.vercel.app`
2. **Test Login** with demo credentials:
   - Username: `admin`
   - Password: `admin123`
3. **Check all features** work correctly

---

## 🔧 **Troubleshooting**

### **Issue: API calls failing**
**Solution:** Check `VITE_API_URL` environment variable and backend CORS settings

### **Issue: Blank screen**
**Solution:** Check browser console for errors, verify environment variables

### **Issue: Login not working**
**Solution:** Verify backend is running and accessible from Vercel

---

## 🎯 **Custom Domain (Optional)**

1. **In Vercel Dashboard**, go to Project Settings
2. **Click** "Domains"
3. **Add** your custom domain (e.g., `erp.vhagro.com`)
4. **Follow DNS instructions** to point your domain to Vercel

---

## 🔄 **Auto-Deployment**

Vercel automatically deploys when you push to GitHub:

```bash
git add .
git commit -m "Update production config"
git push origin main
```

Vercel will automatically build and deploy! ✅

---

## 📊 **Deployment URLs**

- **Production**: `https://operational-erp.vercel.app`
- **Preview**: Auto-generated for each PR
- **Backend**: `https://your-backend.railway.app`

---

## 🎉 **Success!**

Your ERP is now live on Vercel! 🚀

**Next Steps:**
- Share URL with stakeholders
- Set up custom domain
- Configure production database
- Enable monitoring
