"""
Test script to verify AWS credentials and list snapshots
Run this to debug connection issues before using the web UI
"""
from dotenv import load_dotenv
import os
from aws_snapshot_service import AWSSnapshotService
import sys

def test_aws_connection():
    """Test AWS connection and list snapshots"""

    print("=" * 60)
    print("AWS Snapshot Manager - Connection Test")
    print("=" * 60)

    # Load environment variables
    load_dotenv()

    # Check credentials
    aws_profile = os.getenv('AWS_PROFILE')
    aws_access_key = os.getenv('AWS_ACCESS_KEY_ID')

    print("\n📋 Credential Configuration:")
    if aws_profile:
        print(f"  ✅ Using AWS Profile: {aws_profile}")
    elif aws_access_key:
        print(f"  ✅ Using AWS Access Keys")
    else:
        print("  ℹ️  Using default AWS credentials (IAM role or ~/.aws/credentials)")

    # Test region (you can change this)
    test_region = 'us-east-1'
    print(f"\n🌍 Testing Region: {test_region}")

    try:
        # Initialize service
        print("\n🔄 Connecting to AWS...")
        service = AWSSnapshotService(region=test_region, profile=aws_profile)
        print("  ✅ Successfully connected to AWS!")

        # Test EBS snapshots
        print("\n💾 Testing EBS Snapshots:")
        ebs_snapshots = service.get_ebs_snapshots()
        print(f"  Found {len(ebs_snapshots)} EBS snapshot(s)")
        if ebs_snapshots:
            print(f"  Sample: {ebs_snapshots[0]['Snapshot ID']}")

        # Test EC2 AMIs
        print("\n🖥️  Testing EC2 AMIs:")
        ec2_snapshots = service.get_ec2_snapshots()
        print(f"  Found {len(ec2_snapshots)} EC2 AMI(s)")
        if ec2_snapshots:
            print(f"  Sample: {ec2_snapshots[0]['Image ID']}")

        # Test RDS snapshots
        print("\n🗄️  Testing RDS Snapshots:")
        rds_snapshots = service.get_rds_snapshots()
        print(f"  Found {len(rds_snapshots)} RDS snapshot(s)")
        if rds_snapshots:
            print(f"  Sample: {rds_snapshots[0]['Snapshot ID']}")

        # Test regions
        print("\n🌐 Testing Region List:")
        regions = AWSSnapshotService.get_available_regions()
        print(f"  Found {len(regions)} available regions")
        print(f"  Sample regions: {', '.join(regions[:5])}")

        print("\n" + "=" * 60)
        print("✅ All tests passed successfully!")
        print("=" * 60)
        print("\n💡 You can now run: make run")

        return True

    except Exception as e:
        print("\n" + "=" * 60)
        print("❌ Error occurred!")
        print("=" * 60)
        print(f"\nError: {str(e)}")
        print("\n🔧 Troubleshooting:")
        print("  1. Check your .env file has correct credentials")
        print("  2. Verify AWS profile exists: aws configure list")
        print("  3. Test AWS access: aws sts get-caller-identity")
        print("  4. Check IAM permissions for ec2:Describe*, rds:Describe*")

        return False

if __name__ == "__main__":
    success = test_aws_connection()
    sys.exit(0 if success else 1)
