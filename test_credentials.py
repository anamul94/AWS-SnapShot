"""
Quick test to verify AWS credentials are loaded correctly from .env file
"""
from dotenv import load_dotenv
import os
import boto3
from botocore.exceptions import ClientError, NoCredentialsError

# Load environment variables
load_dotenv()

print("=" * 60)
print("AWS Credentials Test")
print("=" * 60)

# Check what's in the .env
aws_profile = os.getenv('AWS_PROFILE')
aws_access_key = os.getenv('AWS_ACCESS_KEY_ID')
aws_secret_key = os.getenv('AWS_SECRET_ACCESS_KEY')

print("\n📋 Credentials Found in .env:")
print(f"  AWS_PROFILE: {'✅ ' + aws_profile if aws_profile else '❌ Not set'}")
print(f"  AWS_ACCESS_KEY_ID: {'✅ Set (hidden)' if aws_access_key else '❌ Not set'}")
print(f"  AWS_SECRET_ACCESS_KEY: {'✅ Set (hidden)' if aws_secret_key else '❌ Not set'}")

print("\n🔄 Testing AWS Connection...")

try:
    # Test with profile if set
    if aws_profile:
        print(f"\n[Test 1] Using AWS Profile: {aws_profile}")
        session = boto3.Session(profile_name=aws_profile, region_name='us-east-1')
        sts = session.client('sts')
        identity = sts.get_caller_identity()
        print(f"  ✅ Success!")
        print(f"  Account: {identity['Account']}")
        print(f"  User/Role: {identity['Arn']}")

    # Test with access keys if set
    elif aws_access_key and aws_secret_key:
        print("\n[Test 2] Using Access Keys from .env")
        session = boto3.Session(
            aws_access_key_id=aws_access_key,
            aws_secret_access_key=aws_secret_key,
            region_name='us-east-1'
        )
        sts = session.client('sts')
        identity = sts.get_caller_identity()
        print(f"  ✅ Success!")
        print(f"  Account: {identity['Account']}")
        print(f"  User/Role: {identity['Arn']}")

    # Test default credentials
    else:
        print("\n[Test 3] Using Default Credentials Chain")
        session = boto3.Session(region_name='us-east-1')
        sts = session.client('sts')
        identity = sts.get_caller_identity()
        print(f"  ✅ Success!")
        print(f"  Account: {identity['Account']}")
        print(f"  User/Role: {identity['Arn']}")

    print("\n" + "=" * 60)
    print("✅ Credentials are working correctly!")
    print("=" * 60)

except NoCredentialsError:
    print("\n" + "=" * 60)
    print("❌ ERROR: No credentials found!")
    print("=" * 60)
    print("\n🔧 Solutions:")
    print("1. Set AWS_PROFILE in .env file")
    print("2. OR set AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY in .env")
    print("3. OR configure AWS CLI: aws configure")

except ClientError as e:
    print("\n" + "=" * 60)
    print(f"❌ ERROR: {e}")
    print("=" * 60)
    print("\n🔧 Check:")
    print("1. Your credentials are correct")
    print("2. Your IAM user has proper permissions")
    print("3. Your profile name is correct (if using profiles)")

except Exception as e:
    print("\n" + "=" * 60)
    print(f"❌ Unexpected Error: {e}")
    print("=" * 60)
