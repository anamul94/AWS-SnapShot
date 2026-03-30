# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

AWS-SnapShot is a web-based tool for non-technical users to query and manage AWS snapshots. It provides an interactive interface to view, filter, and delete EC2, EBS, and RDS snapshots across multiple AWS regions.

**Target Users**: Non-technical customers who need to manage AWS snapshots without CLI knowledge

## Architecture

### Core Components
- **Streamlit Web UI**: Interactive web interface with dataframes, tabs, and filtering
- **Credential Manager**: In-app credential configuration (no file editing required)
- **AWS Snapshot Service**: Unified interface for EC2, EBS, and RDS snapshot operations
- **Multi-Region Manager**: Handles snapshot queries across multiple AWS regions simultaneously
- **Deletion Manager**: Safely deletes selected snapshots with confirmation dialogs
- **Restore Manager**: Restores snapshots to new volumes/instances/databases with configurable parameters

### UI Design Principles
- **Built-in credential manager**: Users can configure AWS credentials directly in the UI without editing files
  - Supports AWS Profiles, Access Keys, and Temporary Credentials
  - Test credentials before saving
  - Update or delete credentials from UI
  - Masked display of sensitive values
- Use Streamlit's dataframe component for sortable/filterable snapshot tables
- Implement tabs for different snapshot types (EC2, EBS, RDS)
- **Two load modes**:
  - **All Regions Mode** (Default): Loads snapshots from all AWS regions, displays in unified table with region column, allows filtering by region in UI
  - **Single Region Mode**: Loads snapshots from one specific region only (faster for large accounts)
- Session state caching for region selection (persists across refreshes)
- Region filter dropdowns within each tab for focused viewing
- Multi-select dropdowns for snapshot selection
- Clear confirmation dialogs before deletion
- Progress indicators for long-running operations
- Designed for non-technical users (no command line, no file editing)

### AWS Integration
- Uses boto3 for AWS SDK interactions
- Requires AWS credentials configuration (AWS CLI profile or environment variables)
- Supports loading from all AWS regions simultaneously or single region
- Deletion works across multiple regions (each snapshot deleted from its source region)
- Snapshot types: EC2 (AMI), EBS (Volume Snapshots), RDS (DB Snapshots)

## Development Commands

### Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Configure AWS credentials (if not already configured)
aws configure
```

### Testing
```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_<module>.py

# Run with coverage
pytest --cov=. --cov-report=html
```

### Running the Application
```bash
# Run Streamlit web UI (default port 8501)
streamlit run app.py

# Run on specific port
streamlit run app.py --server.port 8080

# Run with auto-reload disabled (production)
streamlit run app.py --server.runOnSave false
```

## Important Considerations

### AWS Credentials
- Never hardcode AWS credentials
- Use IAM roles, AWS profiles, or environment variables
- Required IAM permissions:
  - **Query**: `ec2:DescribeSnapshots`, `ec2:DescribeImages`, `rds:DescribeDBSnapshots`, `ec2:DescribeRegions`, `ec2:DescribeAvailabilityZones`
  - **Delete**: `ec2:DeleteSnapshot`, `ec2:DeregisterImage`, `rds:DeleteDBSnapshot`
  - **Restore**: `ec2:CreateVolume`, `rds:RestoreDBInstanceFromDBSnapshot`

### Safety Features
- Always implement confirmation prompts before deletion
- Log all deletion operations
- Show snapshot details (size, creation date, description) before deletion
- Consider implementing dry-run mode for testing

### Error Handling
- Handle AWS API rate limiting (use exponential backoff)
- Gracefully handle missing permissions
- Validate region availability before operations
- Handle partial failures in batch operations



## Deployment for Non-Technical Customers

### Option 1: EC2 Instance
- Deploy Streamlit app on EC2 with public IP
- Use security group to restrict access
- Set up systemd service for auto-restart
- Use nginx as reverse proxy with SSL

### Option 2: Docker Container
- Package as Docker container for easy deployment
- Deploy to ECS, EKS, or customer's infrastructure
- Simpler dependency management

### Option 3: Streamlit Cloud
- Simplest deployment for quick delivery
- Note: Requires public repository or Streamlit Cloud Teams plan
- May not be suitable for enterprise customers with strict security requirements

### Option 4: Local Execution
- Provide executable bundle (PyInstaller)
- Customers run locally on their machine
- Best for customers who prefer on-premise solutions

### Coding Norms
- Modular and Clean code
- Follow coding best practices