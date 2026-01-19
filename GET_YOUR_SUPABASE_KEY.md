# 🔑 **HOW TO GET YOUR SUPABASE ANON KEY**

## 📋 **STEP-BY-STEP GUIDE**

I can see you have Supabase! Your project ID is: `biuwvwxatoyjjesitczy`

---

## 🔍 **GET YOUR ANON KEY (2 minutes)**

### **Step 1: Open Supabase Dashboard**
1. Go to **https://supabase.com/dashboard**
2. You should see your project: `operational-erp` or similar

### **Step 2: Navigate to API Settings**
1. Click on your project
2. In the left sidebar, click **"Settings"** (gear icon ⚙️)
3. Click **"API"** in the settings menu

### **Step 3: Copy Your Keys**

You'll see two important values:

#### **A. Project URL** ✅ (Already set!)
```
https://biuwvwxatoyjjesitczy.supabase.co
```
**This is already in your .env file!**

#### **B. Anon Key** (You need this!)
Look for **"anon" or "public"** key. It will look like:
```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImJpdXd2d3hhdG95ampqZXNpdGN6eSIsInJvbGUiOiJhbm9uIiwiaWF0IjoxNzAwMDAwMDAwLCJleHAiOjIwMTU1NzYwMDB9.xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

**Copy this entire long string!**

---

## ✏️ **UPDATE YOUR .ENV FILE**

### **Step 4: Edit the .env file**

Open `erp-frontend/.env` and replace the xxxxx with your actual anon key:

**Before:**
```env
VITE_SUPABASE_URL=https://biuwvwxatoyjjesitczy.supabase.co
VITE_SUPABASE_ANON_KEY=xxxxx-replace-with-your-actual-anon-key-xxxxx
```

**After:**
```env
VITE_SUPABASE_URL=https://biuwvwxatoyjjesitczy.supabase.co
VITE_SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImJpdXd2d3hhdG95ampqZXNpdGN6eSIsInJvbGUiOiJhbm9uIiwiaWF0IjoxNzAwMDAwMDAwLCJleHAiOjIwMTU1NzYwMDB9.xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

### **Step 5: Save the file**

Make sure to **save** the `.env` file!

---

## 🗄️ **RUN SQL MIGRATIONS**

Before the frontend can show data, you need to create the database tables:

### **Step 1: Open SQL Editor**
1. In Supabase dashboard, click **"SQL Editor"** in sidebar
2. Click **"+ New query"**

### **Step 2: Run Schema**
1. Open file: `database/01_schema.sql`
2. Copy **all contents**
3. Paste into SQL Editor
4. Click **"Run"** (or press Ctrl+Enter)
5. Wait for ✅ **"Success"**

### **Step 3: Run Seed Data**
1. Click **"+ New query"** again
2. Open file: `database/02_seed_data.sql`
3. Copy **all contents**
4. Paste into SQL Editor
5. Click **"Run"**
6. Wait for ✅ **"Success"**

---

## 🔄 **RESTART FRONTEND**

### **Step 6: Restart Dev Server**

```bash
# Stop current server (Ctrl+C in terminal)
# Then:
cd erp-frontend
npm run dev
```

---

## ✅ **TEST IT!**

### **Step 7: Open Your ERP**

1. Go to **http://localhost:3005/**
2. Click **Dashboard**
3. You should see **REAL DATA** from database:
   - Raw Material Stock: **1,370 kg**
   - Finished Goods Stock: **2,200 kg**
   - Expiring Batches: **2**
   - And more!

---

## 🎉 **YOU'RE DONE!**

If you see real numbers (not "0"), **congratulations!** Your database is connected!

---

## 🆘 **TROUBLESHOOTING**

### **"Missing Supabase environment variables"**
- Make sure `.env` file is in `erp-frontend/` folder
- Make sure both variables are set
- No spaces around `=` sign
- Restart dev server

### **"Failed to fetch"**
- Check your anon key is correct
- Check SQL migrations ran successfully
- Check Supabase project is active

### **Still showing "0" or mock data**
- Hard refresh browser: `Ctrl + Shift + R`
- Check browser console (F12) for errors
- Verify tables exist in **Table Editor** in Supabase

---

## 📞 **QUICK REFERENCE**

**Your Supabase Project:**
- **Project ID**: `biuwvwxatoyjjesitczy`
- **Project URL**: `https://biuwvwxatoyjjesitczy.supabase.co`
- **Dashboard**: https://supabase.com/dashboard

**Your .env Location:**
- File: `erp-frontend/.env`
- Must have: `VITE_SUPABASE_URL` and `VITE_SUPABASE_ANON_KEY`

**SQL Files:**
- Schema: `database/01_schema.sql`
- Data: `database/02_seed_data.sql`

---

**🔑 GET YOUR ANON KEY AND UPDATE .ENV FILE!**
