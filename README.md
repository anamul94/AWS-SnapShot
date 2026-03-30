# AWS Snapshot Manager ☁️

Interactive web-based tool for managing AWS EBS, EC2 AMI, and RDS snapshots across multiple regions. Built with Streamlit for non-technical users.

> **⚡ Want to start immediately?** See [QUICKSTART.txt](QUICKSTART.txt) for the fastest setup!

## Features ✨

- 🔑 **Built-in Credential Manager** - Configure AWS credentials directly in the UI (no file editing!)
- 🌍 **Multi-region support** - Load snapshots from ALL AWS regions at once
- 🎯 **Smart filtering** - Filter by region in the UI after loading
- 💾 **EBS Snapshots** - View, manage, and restore EBS volume snapshots
- 🖥️ **EC2 AMIs** - Manage EC2 AMI images (with launch instructions)
- 🗄️ **RDS Snapshots** - Handle and restore RDS database snapshots
- 🔄 **Restore functionality** - Restore snapshots to new volumes/databases with full configuration
- 🔍 **Interactive filtering** - Sort and filter snapshots with ease
- 🗑️ **Batch deletion** - Select and delete multiple snapshots at once
- 💾 **Cached preferences** - Region selection persists across refreshes
- ⚡ **Real-time updates** - Automatic refresh after operations
- 🔒 **Safe operations** - Confirmation dialogs for all critical actions
- 👥 **Non-technical friendly** - Designed for users without technical knowledge

## 🚀 Quick Start

**Step 1:** Run setup script

**Step 2:** Run the application

**Step 3:** Configure AWS credentials in the app UI

👉 **[See detailed setup instructions](SETUP.md)** 👈

### Super Quick Commands

**Windows:**
```cmd
setup.bat
run.bat
```

**Linux/macOS:**
```bash
make setup
make run
```

Then configure credentials directly in the web interface - no file editing needed!

## 📖 Documentation

- **[SETUP.md](SETUP.md)** - Detailed setup instructions for Windows and Linux/macOS
- **[USER-GUIDE.md](USER-GUIDE.md)** - Step-by-step guide for non-technical users
- **[CLAUDE.md](CLAUDE.md)** - Technical documentation for developers

## 🎯 Basic Usage

1. **Configure Credentials** - In the app sidebar, click "🔑 AWS Credentials"
2. **Load Snapshots** - Click "🔄 Load Snapshots" button
3. **View & Filter** - Browse tabs and filter by region
4. **Delete/Restore** - Select snapshots and perform actions

👉 **[See detailed usage guide](USER-GUIDE.md)** 👈

## Required AWS Permissions 🔐

Your AWS credentials need these IAM permissions:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "ec2:DescribeSnapshots",
        "ec2:DeleteSnapshot",
        "ec2:CreateVolume",
        "ec2:DescribeImages",
        "ec2:DeregisterImage",
        "ec2:DescribeRegions",
        "ec2:DescribeAvailabilityZones",
        "rds:DescribeDBSnapshots",
        "rds:DeleteDBSnapshot",
        "rds:RestoreDBInstanceFromDBSnapshot"
      ],
      "Resource": "*"
    }
  ]
}
```

**Permissions Breakdown:**
- **Query Operations**: `Describe*` permissions for viewing snapshots
- **Delete Operations**: `DeleteSnapshot`, `DeregisterImage`, `DeleteDBSnapshot`
- **Restore Operations**: `CreateVolume` (EBS), `RestoreDBInstanceFromDBSnapshot` (RDS)

## Project Structure 📁

```
AWS-SnapShot/
├── app.py                    # Streamlit UI application
├── aws_snapshot_service.py   # AWS SDK integration layer
├── test_connection.py        # AWS connection test script
├── requirements.txt          # Python dependencies
│
├── Makefile                  # Linux/macOS automation commands
├── setup.bat                 # Windows setup script (Command Prompt)
├── run.bat                   # Windows run script (Command Prompt)
├── test-connection.bat       # Windows test script (Command Prompt)
├── clean.bat                 # Windows cleanup script (Command Prompt)
├── setup.ps1                 # Windows setup script (PowerShell)
├── run.ps1                   # Windows run script (PowerShell)
│
├── .env.example             # Environment template
├── .env                     # Your credentials (not in git)
├── .gitignore              # Git ignore rules
├── CLAUDE.md               # AI assistant guidance
└── README.md               # This file
```

## Dependencies 📦

- **boto3** - AWS SDK for Python
- **streamlit** - Web UI framework
- **python-dotenv** - Environment variable management
- **pandas** - Data manipulation and display

## 🆘 Common Issues

**Credentials not working?**
- Use "🧪 Test" button in the app
- Get fresh credentials from AWS Console

**App won't start?**
- Check Python is installed
- Manually open: http://localhost:8501

**Need more help?**
- See [SETUP.md](SETUP.md) for troubleshooting

---

Made with ❤️ for easy AWS snapshot management
