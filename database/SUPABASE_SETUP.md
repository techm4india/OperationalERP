# 🗄️ **SUPABASE DATABASE SETUP**

## ✅ **COMPLETE DATABASE FOR YOUR ERP**

---

## 📋 **STEP 1: CREATE SUPABASE PROJECT**

1. Go to **https://supabase.com**
2. Click **"Start your project"**
3. Sign in with GitHub/Google
4. Click **"New Project"**
5. Fill in:
   - **Name**: `operational-erp`
   - **Database Password**: (save this!)
   - **Region**: Choose closest to you
6. Click **"Create new project"**
7. Wait 2-3 minutes for setup

---

## 🔑 **STEP 2: GET YOUR CREDENTIALS**

After project is created:

1. Click **"Settings"** (gear icon) in sidebar
2. Click **"API"**
3. Copy these values:

```
Project URL: https://xxxxxxxxxxxxx.supabase.co
anon/public key: eyJhbGc...
service_role key: eyJhbGc... (keep this secret!)
```

---

## 📊 **STEP 3: RUN SQL MIGRATIONS**

1. In Supabase dashboard, click **"SQL Editor"**
2. Click **"New query"**
3. Copy and paste the SQL from `database/01_schema.sql`
4. Click **"Run"**
5. Repeat for `02_seed_data.sql`

---

## ⚙️ **STEP 4: UPDATE FRONTEND**

1. Create file `erp-frontend/.env`:

```env
VITE_SUPABASE_URL=https://xxxxxxxxxxxxx.supabase.co
VITE_SUPABASE_ANON_KEY=eyJhbGc...
```

2. Install Supabase client:

```bash
cd erp-frontend
npm install @supabase/supabase-js
```

3. Restart frontend:

```bash
npm run dev
```

---

## ✅ **STEP 5: TEST**

1. Open http://localhost:3004/
2. Go to Dashboard - see real KPIs
3. Go to Inventory - see real stock data
4. Go to Production - see real orders
5. All data is now LIVE from Supabase!

---

## 🔒 **SECURITY (ROW LEVEL SECURITY)**

Supabase automatically enables RLS. The SQL includes policies for:
- Read access for authenticated users
- Write access based on user roles
- Admin full access

---

## 📈 **WHAT YOU GET**

- ✅ Real PostgreSQL database (not SQLite)
- ✅ Real-time updates
- ✅ Auto-generated REST API
- ✅ Built-in authentication
- ✅ Storage for files
- ✅ Edge functions support
- ✅ Free tier: 500 MB database, 2 GB bandwidth

---

## 🚀 **NEXT STEPS**

1. Run migrations (Step 3)
2. Update .env file (Step 4)
3. Restart frontend
4. **Everything will work with real data!**

---

**⚡ ALL FEATURES WILL BE FUNCTIONAL!**
