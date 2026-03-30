"""
Detailed credential debugging tool
Shows exactly what's in your .env and tests each credential type
"""
from dotenv import load_dotenv
import os
import boto3
from botocore.exceptions import ClientError, NoCredentialsError

# Load environment variables
load_dotenv()

print("=" * 70)
print("AWS CREDENTIAL DEBUGGING TOOL")
print("=" * 70)

# Get raw values from .env
aws_profile = os.getenv('AWS_PROFILE', '')
aws_access_key = os.getenv('AWS_ACCESS_KEY_ID', '')
aws_secret_key = os.getenv('AWS_SECRET_ACCESS_KEY', '')
aws_session_token = os.getenv('AWS_SESSION_TOKEN', '')

print("\n📋 RAW VALUES FROM .env FILE:")
print(f"  AWS_PROFILE: '{aws_profile}'")
print(f"  AWS_ACCESS_KEY_ID: '{aws_access_key}'")
print(f"  AWS_SECRET_ACCESS_KEY: '{aws_secret_key[:10]}...' (length: {len(aws_secret_key)})" if aws_secret_key else "  AWS_SECRET_ACCESS_KEY: (empty)")
print(f"  AWS_SESSION_TOKEN: '{aws_session_token[:20]}...' (length: {len(aws_session_token)})" if aws_session_token else "  AWS_SESSION_TOKEN: (empty)")

# Check for issues
print("\n🔍 VALIDATION CHECKS:")

issues = []

if aws_profile.strip() and (aws_access_key.strip() or aws_secret_key.strip()):
    issues.append("❌ Both AWS_PROFILE and access keys are set! Only use ONE method.")

if aws_access_key.strip() and not aws_secret_key.strip():
    issues.append("❌ AWS_ACCESS_KEY_ID is set but AWS_SECRET_ACCESS_KEY is missing!")

if aws_secret_key.strip() and not aws_access_key.strip():
    issues.append("❌ AWS_SECRET_ACCESS_KEY is set but AWS_ACCESS_KEY_ID is missing!")

if aws_access_key.strip():
    if aws_access_key != aws_access_key.strip():
        issues.append("⚠️  AWS_ACCESS_KEY_ID has leading/trailing spaces")
    if aws_access_key.startswith('ASIA') and not aws_session_token.strip():
        issues.append("❌ AWS_ACCESS_KEY_ID starts with 'ASIA' (temporary credentials) but AWS_SESSION_TOKEN is missing!")
    if not aws_access_key.startswith('AKIA') and not aws_access_key.startswith('ASIA'):
        issues.append("⚠️  AWS_ACCESS_KEY_ID doesn't start with AKIA or ASIA (might be invalid)")

if aws_secret_key.strip():
    if aws_secret_key != aws_secret_key.strip():
        issues.append("⚠️  AWS_SECRET_ACCESS_KEY has leading/trailing spaces")
    if len(aws_secret_key.strip()) != 40:
        issues.append(f"⚠️  AWS_SECRET_ACCESS_KEY length is {len(aws_secret_key.strip())} (should be 40)")

if issues:
    for issue in issues:
        print(f"  {issue}")
else:
    print("  ✅ No formatting issues detected")

# Determine which method will be used
print("\n🎯 CREDENTIAL METHOD TO BE USED:")
if aws_profile.strip():
    print(f"  → AWS Profile: '{aws_profile.strip()}'")
    cred_method = "profile"
elif aws_access_key.strip() and aws_secret_key.strip():
    if aws_session_token.strip():
        print(f"  → Temporary Access Keys with Session Token")
        cred_method = "temp_keys"
    else:
        print(f"  → Access Keys (permanent)")
        cred_method = "keys"
else:
    print(f"  → Default credential chain (IAM role, default profile, etc.)")
    cred_method = "default"

# Test the credentials
print("\n🧪 TESTING AWS CONNECTION:")
print("-" * 70)

try:
    # Build session params
    session_params = {'region_name': 'us-east-1'}

    if cred_method == "profile":
        session_params['profile_name'] = aws_profile.strip()
    elif cred_method in ["keys", "temp_keys"]:
        session_params['aws_access_key_id'] = aws_access_key.strip()
        session_params['aws_secret_access_key'] = aws_secret_key.strip()
        if cred_method == "temp_keys":
            session_params['aws_session_token'] = aws_session_token.strip()

    print(f"Creating session with: {', '.join([k for k in session_params.keys() if k != 'aws_secret_access_key' and k != 'aws_session_token'])}")

    session = boto3.Session(**session_params)
    sts = session.client('sts')

    print("Calling sts.get_caller_identity()...")
    identity = sts.get_caller_identity()

    print("\n" + "=" * 70)
    print("✅ SUCCESS! Credentials are working correctly!")
    print("=" * 70)
    print(f"\n📊 AWS Account Information:")
    print(f"  Account ID: {identity['Account']}")
    print(f"  User/Role ARN: {identity['Arn']}")
    print(f"  User ID: {identity['UserId']}")

    # Try to list a snapshot to verify permissions
    print(f"\n🔐 Testing EC2 Permissions:")
    ec2 = session.client('ec2', region_name='us-east-1')
    try:
        response = ec2.describe_snapshots(OwnerIds=['self'], MaxResults=1)
        print(f"  ✅ Can list snapshots (found {len(response.get('Snapshots', []))} in us-east-1)")
    except ClientError as e:
        print(f"  ❌ Cannot list snapshots: {e.response['Error']['Code']}")
        print(f"     Message: {e.response['Error']['Message']}")

except NoCredentialsError as e:
    print("\n" + "=" * 70)
    print("❌ ERROR: No credentials could be found!")
    print("=" * 70)
    print("\n🔧 SOLUTIONS:")
    print("1. If using profile: Check ~/.aws/credentials has the profile")
    print("2. If using access keys: Verify they're set correctly in .env")
    print("3. Run 'aws configure' to set up default credentials")

except ClientError as e:
    error_code = e.response['Error']['Code']
    error_msg = e.response['Error']['Message']

    print("\n" + "=" * 70)
    print(f"❌ AWS ERROR: {error_code}")
    print("=" * 70)
    print(f"\nMessage: {error_msg}")

    print("\n🔧 COMMON SOLUTIONS:")

    if error_code == 'InvalidClientTokenId':
        print("  • Your AWS_ACCESS_KEY_ID is invalid or doesn't exist")
        print("  • Check for typos in your access key")
        print("  • Verify the access key wasn't deleted in AWS IAM")

    elif error_code == 'SignatureDoesNotMatch':
        print("  • Your AWS_SECRET_ACCESS_KEY is incorrect")
        print("  • Check for typos or extra spaces")
        print("  • Make sure you copied the full secret key")

    elif error_code == 'AuthFailure':
        print("  • Your credentials are invalid or expired")
        print("  • For temporary credentials, check if expired")
        print("  • Verify credentials in AWS IAM console")

    elif error_code == 'InvalidToken' or error_code == 'ExpiredToken':
        print("  • Your session token is expired or invalid")
        print("  • Get new temporary credentials")
        print("  • If using AWS SSO, re-login: aws sso login")

    else:
        print(f"  • Check AWS IAM for credential status")
        print(f"  • Verify the credentials have proper permissions")

except Exception as e:
    print("\n" + "=" * 70)
    print(f"❌ UNEXPECTED ERROR: {type(e).__name__}")
    print("=" * 70)
    print(f"\n{str(e)}")

print("\n" + "=" * 70)
print("💡 RECOMMENDATIONS:")
print("=" * 70)

# Show .env file recommendations
print("\nYour .env file should look like this:")

if cred_method == "profile":
    print("""
# Comment out or remove these lines:
# AWS_ACCESS_KEY_ID=...
# AWS_SECRET_ACCESS_KEY=...

# Use only this:
AWS_PROFILE=your-profile-name
""")
elif cred_method in ["keys", "temp_keys"]:
    print("""
# Comment out or remove this line:
# AWS_PROFILE=...

# Use only these (NO quotes, NO spaces):
AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE
AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
""")
    if cred_method == "temp_keys":
        print("# For temporary credentials, also add:")
        print("AWS_SESSION_TOKEN=your_session_token_here")

print("\n✅ Run this script again after fixing your .env file")
print("=" * 70)
