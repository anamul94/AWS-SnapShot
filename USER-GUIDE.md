# AWS Snapshot Manager - User Guide for Non-Technical Users

This guide is for people who are **NOT** comfortable with command lines or editing files.

## 🚀 Quick Start (3 Steps)

### Step 1: Open the Application

**Windows:**
- Double-click `run.bat`

**Mac/Linux:**
- Open Terminal
- Navigate to the folder
- Type: `make run`

The app will open in your web browser automatically!

---

### Step 2: Configure AWS Credentials

You'll see the app interface. In the **sidebar** (left side), look for:

**"🔑 Configure AWS Credentials ⚠️"** (if no credentials)
or
**"🔑 AWS Credentials ✅"** (if already configured)

← Click to expand this section

Now follow these steps:

#### Option A: Using Access Keys (Easiest)

1. **Get your AWS credentials:**
   - Go to: https://console.aws.amazon.com/iam/
   - Login to AWS
   - Click: **Users** → Your username → **Security credentials** tab
   - Scroll to **Access keys** section
   - Click: **Create access key**
   - **Copy both values** that appear:
     - Access Key ID (looks like: `AKIAIOSFODNN7EXAMPLE`)
     - Secret Access Key (looks like: `wJalrXUtn...`)

2. **In the app:**
   - Select: **"Access Keys"**
   - Paste the **Access Key ID**
   - Paste the **Secret Access Key**
   - Click: **"💾 Save Access Keys"**

3. **Test it works:**
   - Click: **"🧪 Test"** button
   - You should see: ✅ Valid! message

4. **Refresh the page** (press F5 or refresh button in browser)

**Note:** You can also click **"🗑️ Delete"** to remove credentials, or update them anytime by entering new values and saving.

#### Option B: Using AWS Profile (If you have AWS CLI)

1. In the app, select: **"AWS Profile"**
2. Enter your profile name (usually "default")
3. Click: **"💾 Save Profile"**
4. Click: **"🧪 Test"** to verify
5. **Refresh the page** (F5)

---

### Step 3: Use the App

1. **Load Snapshots:**
   - Click: **"🔄 Load Snapshots"** button in the sidebar
   - Wait a few seconds (it's loading from AWS)

2. **View Snapshots:**
   - Click on tabs: **EBS**, **EC2 AMI**, or **RDS**
   - You'll see all your snapshots in a table

3. **Filter by Region:**
   - Use the dropdown to select a specific region
   - Or leave it on "All Regions" to see everything

4. **Delete Snapshots:**
   - Select snapshots from the dropdown (under "Delete Snapshots" section)
   - Click: **"🗑️ Delete Selected"**
   - **Confirm** the deletion (you'll see details first)
   - Click: **"✅ Confirm Delete"**

5. **Restore Snapshots:**
   - Select ONE snapshot from the dropdown (under "Restore Snapshots" section)
   - Click: **"🔄 Restore"**
   - Fill in the required information
   - Click: **"✅ Create Volume"** or **"✅ Restore Database"**

---

## 📋 Common Questions

### Q: Where do I get AWS credentials?

**A:** From the AWS Console:
1. Go to: https://console.aws.amazon.com/iam/
2. Click: **Users** → Your username → **Security credentials**
3. Create new access key
4. Copy both the Access Key ID and Secret Key

### Q: How do I change credentials?

**A:** In the app:
1. Expand: **"🔑 Configure AWS Credentials"**
2. Enter new credentials
3. Click: **"💾 Save"**
4. Click: **"🗑️ Delete Credentials"** first if needed
5. Refresh the page

### Q: How do I know if credentials are working?

**A:**
1. Look at the top of the sidebar
2. You should see: **✅ AWS Profile: ...** or **✅ Access Keys: ...**
3. Click: **"🧪 Test Current Credentials"** to verify
4. Try clicking **"🔄 Load Snapshots"** - if it works, credentials are good!

### Q: What if I see "⚠️ No credentials configured"?

**A:** Your credentials aren't set up yet:
1. Expand: **"🔑 Configure AWS Credentials"**
2. Follow the instructions above to add them

### Q: Can I delete credentials?

**A:** Yes!
1. Expand: **"🔑 Configure AWS Credentials"**
2. Click: **"🗑️ Delete Credentials"**
3. Refresh the page

### Q: The app says "AuthFailure" or "Invalid credentials"?

**A:** Your credentials are wrong or expired:
1. **Delete old credentials**: Click "🗑️ Delete Credentials"
2. **Get fresh credentials** from AWS Console
3. **Enter them again** in the app
4. **Test**: Click "🧪 Test Current Credentials"

### Q: Do I need to edit any files?

**A:** **NO!** Everything is done in the web interface. No command line, no file editing!

---

## 🎯 Step-by-Step Screenshots Guide

### Where to find Credential Configuration:

```
┌─────────────────────────────────────┐
│ ☁️ AWS Snapshot Manager             │
├─────────────────────────────────────┤
│                                     │
│  SIDEBAR (LEFT):                    │
│  ┌───────────────────────────────┐  │
│  │ ⚙️ Configuration              │  │
│  │                               │  │
│  │ ╔═══════════════════════════╗ │  │
│  │ ║ 🔑 AWS Credentials ✅     ║ │  │
│  │ ║    (click to expand) ▼    ║ │  │
│  │ ╚═══════════════════════════╝ │  │
│  │                               │  │
│  │ 🌍 Region Selection           │  │
│  └───────────────────────────────┘  │
```

If not configured, you'll see:
```
│  │ ╔═══════════════════════════╗ │  │
│  │ ║ 🔑 Configure AWS          ║ │  │
│  │ ║    Credentials ⚠️         ║ │  │
│  │ ║    (click to expand) ▼    ║ │  │
│  │ ╚═══════════════════════════╝ │  │
```

### What you'll see when expanded:

```
┌─────────────────────────────────────┐
│ 🔑 AWS Credentials                   │
├─────────────────────────────────────┤
│                                     │
│ ✅ Status: Access Keys              │
│ ℹ️  Access Key: AKIAZ7SALE...       │
│                                     │
│ ───────────────────────────────    │
│                                     │
│ [🧪 Test]      [🗑️ Delete]         │
│                                     │
│ ───────────────────────────────    │
│                                     │
│ Add/Update Credentials              │
│                                     │
│ ○ AWS Profile                       │
│ ● Access Keys ← Selected            │
│                                     │
│ Access Key ID:                      │
│ [____________________________]       │
│                                     │
│ Secret Access Key:                  │
│ [____________________________]       │
│                                     │
│ ⚠️ Important: No quotes, no spaces! │
│                                     │
│ [💾 Save Access Keys]               │
│                                     │
└─────────────────────────────────────┘
```

---

## ✅ Checklist for First-Time Users

- [ ] Open the app (`run.bat` on Windows)
- [ ] Expand "🔑 Configure AWS Credentials" in sidebar
- [ ] Get AWS credentials from AWS Console
- [ ] Enter credentials in the form
- [ ] Click "💾 Save"
- [ ] Click "🧪 Test Current Credentials"
- [ ] See ✅ Success message
- [ ] Refresh the page (F5)
- [ ] Click "🔄 Load Snapshots"
- [ ] See your snapshots appear!

---

## 🆘 Need Help?

If something doesn't work:

1. **Check credentials**: Click "🧪 Test Current Credentials"
2. **Try fresh credentials**: Get new ones from AWS Console
3. **Restart the app**: Close and run `run.bat` again
4. **Check internet connection**: Make sure you can reach AWS

---

## 🎉 You're Done!

Now you can:
- ✅ View all your AWS snapshots
- ✅ Filter by region
- ✅ Delete old snapshots
- ✅ Restore snapshots
- ✅ Manage credentials easily

**No technical knowledge required!** 🎊
