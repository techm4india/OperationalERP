# 🔑 **CREATE GITHUB TOKEN - STEP BY STEP**

## **Follow These Exact Steps:**

### **Step 1: Open GitHub Token Page**

**Click this link:** https://github.com/settings/tokens/new

### **Step 2: Fill Out Form**

| Field | Value |
|-------|-------|
| **Note** | `OperationalERP-Deploy` |
| **Expiration** | 90 days |
| **Scopes - Check these:** | |
| ✅ | `repo` (check the main box, all sub-boxes will auto-check) |
| ✅ | `workflow` |

### **Step 3: Generate**

1. Scroll to bottom
2. Click green "**Generate token**" button
3. **COPY THE TOKEN** (looks like `ghp_xxxxxxxxxxxxxxxxxxxx`)
4. **SAVE IT SOMEWHERE** (you won't see it again!)

---

## **Step 4: Use Token to Push**

**Once you have the token, run this command:**

```bash
cd C:\final-repo\OperationalERP
git push https://Maheshthanniru:YOUR_TOKEN_HERE@github.com/techm4india/OperationalERP.git main
```

**Replace `YOUR_TOKEN_HERE` with your actual token!**

**Example:**
```bash
git push https://Maheshthanniru:ghp_1234567890abcdefghijklmnopqrstuvwxyz@github.com/techm4india/OperationalERP.git main
```

---

## **Alternative: Use Git Credential Manager**

**Or run these commands:**

```bash
cd C:\final-repo\OperationalERP

# Remove old credential
git credential reject protocol=https host=github.com

# Try push again (it will ask for credentials)
git push -u origin main

# When prompted:
# Username: Maheshthanniru
# Password: <paste your token here>
```

---

## 🎯 **QUICK SUMMARY:**

1. **Create token**: https://github.com/settings/tokens/new
2. **Check**: `repo` + `workflow`
3. **Copy token**
4. **Run command** with token in URL

**After this, you'll be on GitHub and ready to deploy to Vercel!** ✅
