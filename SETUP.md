# AWS Snapshot Manager - Setup Guide

Simple setup instructions to get started quickly.

---

## 🚀 Quick Setup

### Windows Users

1. **Run Setup:**
   ```cmd
   setup.bat
   ```

2. **Run Application:**
   ```cmd
   run.bat
   ```

3. **Configure Credentials in the App:**
   - Open the app (should open in browser automatically)
   - In sidebar, click **"🔑 Configure AWS Credentials"**
   - Enter your AWS credentials
   - Click **"💾 Save"**
   - Click **"🧪 Test"** to verify
   - Refresh page (F5)

**Done!** Start using the app.

---

### Linux/macOS Users

1. **Run Setup:**
   ```bash
   make setup
   ```

2. **Run Application:**
   ```bash
   make run
   ```

3. **Configure Credentials in the App:**
   - Open the app (should open in browser automatically)
   - In sidebar, click **"🔑 Configure AWS Credentials"**
   - Enter your AWS credentials
   - Click **"💾 Save"**
   - Click **"🧪 Test"** to verify
   - Refresh page (F5)

**Done!** Start using the app.

---

## 🔑 Getting AWS Credentials

Don't have AWS credentials? Get them here:

1. Go to: https://console.aws.amazon.com/iam/
2. Click: **Users** → Your username → **Security credentials** tab
3. Scroll to: **Access keys** section
4. Click: **Create access key**
5. Copy both values:
   - Access Key ID (starts with AKIA)
   - Secret Access Key (40 characters)
6. Paste into the app

---

## 📁 What Gets Installed

The setup creates:
- `venv/` folder - Python virtual environment (isolated Python packages)
- `.env` file - Your AWS credentials (created when you save credentials in the app)

---

## ❓ Troubleshooting

### "Python not found" error

**Windows:**
- Install Python from: https://www.python.org/
- During installation, check "Add Python to PATH"
- Restart Command Prompt

**Linux/macOS:**
```bash
# Ubuntu/Debian
sudo apt install python3 python3-venv

# macOS
brew install python3
```

### App won't open

- Manually open: http://localhost:8501
- Check if port 8501 is already in use
- Try: `streamlit run app.py --server.port 8080`

### Credentials not working

- Click **"🧪 Test"** button in the app
- Make sure you copied both Access Key and Secret Key
- No quotes, no spaces
- Get fresh credentials from AWS Console

---

## 🎯 Next Steps

After setup:

1. **Load Snapshots:**
   - Click "🔄 Load Snapshots" in sidebar
   - Choose "All Regions" or "Single Region"

2. **View Snapshots:**
   - Browse tabs: EBS, EC2 AMI, RDS
   - Filter by region using dropdown

3. **Delete Snapshots:**
   - Select snapshots from dropdown
   - Click "🗑️ Delete Selected"
   - Confirm deletion

4. **Restore Snapshots:**
   - Select ONE snapshot
   - Click "🔄 Restore"
   - Fill in the form
   - Submit

---

## 📚 More Help

- **For non-technical users:** See [USER-GUIDE.md](USER-GUIDE.md)
- **Full documentation:** See [README.md](README.md)
- **For developers:** See [CLAUDE.md](CLAUDE.md)

---

## 🧹 Uninstall

To remove everything:

**Windows:**
```cmd
clean.bat
del .env
```

**Linux/macOS:**
```bash
make clean
rm .env
```

This removes the virtual environment and credentials.
