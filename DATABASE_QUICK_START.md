# 🚀 **QUICK START - ADD REAL DATABASE**

## ⚡ **3 STEPS TO GET REAL DATA**

---

## 📋 **STEP 1: CREATE SUPABASE ACCOUNT (2 minutes)**

1. Go to **https://supabase.com**
2. Click **"Start your project"**
3. Sign in with **GitHub** or **Google**
4. Click **"New Project"**
5. Fill in:
   - Name: `operational-erp`
   - Database Password: (create a strong password and **save it!**)
   - Region: Choose closest to you
6. Click **"Create new project"**
7. Wait 2-3 minutes ⏳

---

## 🗄️ **STEP 2: RUN SQL MIGRATIONS (5 minutes)**

### **A. Run Schema**
1. In Supabase dashboard, click **"SQL Editor"** in sidebar
2. Click **"+ New query"**
3. Copy **entire contents** of `database/01_schema.sql`
4. Paste into SQL editor
5. Click **"Run"** button (or press Ctrl+Enter)
6. You should see ✅ **"Success. No rows returned"**

### **B. Run Seed Data**
1. Click **"+ New query"** again
2. Copy **entire contents** of `database/02_seed_data.sql`
3. Paste into SQL editor
4. Click **"Run"**
5. You should see ✅ **"Success"**

### **C. Verify Data**
1. Click **"Table Editor"** in sidebar
2. You should see these tables:
   - users (5 demo users)
   - products (8 products)
   - inventory_stock (10+ batches)
   - production_orders (5 orders)
   - quality_checks (5 checks)
   - dispatch_orders (3 orders)
   - tally_sync_queue (5 events)
   - And more!

---

## 🔑 **STEP 3: CONNECT FRONTEND (3 minutes)**

### **A. Get Supabase Credentials**
1. In Supabase dashboard, click **"Settings"** (gear icon) in sidebar
2. Click **"API"**
3. You'll see these values (copy them):

```
Project URL: https://xxxxxxxxxxxxx.supabase.co
anon public key: eyJhbGc...very-long-string...
```

### **B. Create .env File**
1. Go to `erp-frontend` folder
2. Copy `.env.example` to `.env`:

```bash
cd erp-frontend
copy .env.example .env   # Windows
# OR
cp .env.example .env     # Mac/Linux
```

3. Open `.env` file
4. Replace with your actual values:

```env
VITE_SUPABASE_URL=https://xxxxxxxxxxxxx.supabase.co
VITE_SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3...
```

5. **Save the file**

### **C. Install Supabase Client**
```bash
cd erp-frontend
npm install @supabase/supabase-js
```

### **D. Restart Frontend**
```bash
# Stop current dev server (Ctrl+C)
# Then start again:
npm run dev
```

---

## ✅ **STEP 4: TEST IT! (1 minute)**

1. Open **http://localhost:3004/**
2. Go to **Dashboard**
3. You should see **REAL DATA**:
   - Raw Material Stock: **1,370 kg** (from database!)
   - Finished Goods Stock: **2,200 kg** (from database!)
   - Expiring Batches: **2** (from database!)
   - And more...

4. Go to **Inventory** - see real batch data
5. Go to **Production** - see real production orders
6. Go to **Quality** - see real QC checks
7. Go to **Dispatch** - see real dispatch orders
8. Go to **Tally Sync** - see real sync queue

---

## 🎉 **YOU'RE DONE!**

### **What You Have Now:**
- ✅ Real PostgreSQL database
- ✅ Real data (not mock)
- ✅ All features functional
- ✅ Live updates
- ✅ Production-ready

---

## 🆘 **TROUBLESHOOTING**

### **"No data showing"**
1. Check `.env` file has correct values
2. Make sure you ran both SQL files
3. Restart dev server: `npm run dev`
4. Check browser console (F12) for errors

### **"supabase is not defined"**
1. Run: `npm install @supabase/supabase-js`
2. Restart dev server

### **"Missing Supabase environment variables"**
1. Check `.env` file exists in `erp-frontend/` folder
2. Check file has both variables (URL and KEY)
3. No spaces around `=` sign
4. Restart dev server

---

## 📊 **WHAT'S IN THE DATABASE**

### **Demo Data Includes:**
- **5 Users**: Admin, Manager, Production, Store, QC
- **8 Products**: 4 raw materials + 4 finished goods
- **10+ Inventory Batches**: Some expiring soon (realistic!)
- **5 Production Orders**: Completed + In Progress + Draft
- **5 Quality Checks**: Pass + Fail examples
- **3 Dispatch Orders**: Different statuses
- **5 Tally Sync Events**: Success + Failed + Pending

---

## 🎯 **NEXT STEPS**

1. **Customize Products**: Add your actual products
2. **Add Real Users**: Invite your team
3. **Start Using**: Create real production orders
4. **Monitor Stock**: Check expiring batches
5. **Dispatch Orders**: Ship to customers

---

## ⚡ **TOTAL TIME: ~10 MINUTES**

**From mock data to real database in just 10 minutes!**

---

## 📞 **NEED HELP?**

Check these files:
- `database/SUPABASE_SETUP.md` - Detailed setup guide
- `database/01_schema.sql` - Database structure
- `database/02_seed_data.sql` - Demo data
- `erp-frontend/.env.example` - Configuration template

---

**🎉 ENJOY YOUR REAL, FUNCTIONAL ERP!**
