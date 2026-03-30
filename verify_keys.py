"""
Direct test of access keys - shows EXACTLY what's being read and tests them
"""
from dotenv import load_dotenv
import os
import boto3
from botocore.exceptions import ClientError, NoCredentialsError

# Load .env
load_dotenv()

print("=" * 80)
print("DIRECT ACCESS KEY VERIFICATION")
print("=" * 80)

# Get the raw values
access_key = os.getenv('AWS_ACCESS_KEY_ID', '')
secret_key = os.getenv('AWS_SECRET_ACCESS_KEY', '')
session_token = os.getenv('AWS_SESSION_TOKEN', '')
profile = os.getenv('AWS_PROFILE', '')

# Show what we got (safely)
print("\n📋 VALUES READ FROM .env:")
print(f"  AWS_PROFILE: '{profile}'")
print(f"  AWS_ACCESS_KEY_ID: '{access_key}'")
print(f"  AWS_SECRET_ACCESS_KEY: '{secret_key[:10]}...' (length: {len(secret_key)})")
if session_token:
    print(f"  AWS_SESSION_TOKEN: '{session_token[:20]}...' (length: {len(session_token)})")

# Check for issues
print("\n🔍 CHECKING FOR ISSUES:")

if profile and access_key:
    print("  ⚠️  WARNING: Both AWS_PROFILE and AWS_ACCESS_KEY_ID are set!")
    print("     Please comment out AWS_PROFILE in .env to use access keys")
    print("\nTo fix your .env, it should look like:")
    print("""
# Comment out the profile line:
# AWS_PROFILE=default

# Keep only access keys:
AWS_ACCESS_KEY_ID=your_key_here
AWS_SECRET_ACCESS_KEY=your_secret_here
""")
    print("\nCurrently, AWS_PROFILE takes priority, that's why it works.")
    exit(1)

if not access_key:
    print("  ❌ AWS_ACCESS_KEY_ID is empty!")
    exit(1)

if not secret_key:
    print("  ❌ AWS_SECRET_ACCESS_KEY is empty!")
    exit(1)

# Check format
issues = []

if access_key != access_key.strip():
    issues.append("Access key has whitespace")
if secret_key != secret_key.strip():
    issues.append("Secret key has whitespace")

if not access_key.startswith('AKIA') and not access_key.startswith('ASIA'):
    issues.append("Access key doesn't start with AKIA or ASIA")

if access_key.startswith('ASIA') and not session_token:
    issues.append("Access key starts with ASIA (temporary) but no session token")

if len(secret_key.strip()) != 40:
    issues.append(f"Secret key length is {len(secret_key.strip())}, should be 40")

if issues:
    print("  ❌ PROBLEMS FOUND:")
    for issue in issues:
        print(f"     - {issue}")
    print("\n  Your credentials appear to be incorrectly formatted!")
else:
    print("  ✅ Format looks correct")

# Strip whitespace
access_key = access_key.strip()
secret_key = secret_key.strip()
session_token = session_token.strip()

print("\n🧪 TESTING WITH AWS (using sts.get_caller_identity):")
print("-" * 80)

try:
    # Create session with explicit credentials (no profile)
    session_kwargs = {
        'aws_access_key_id': access_key,
        'aws_secret_access_key': secret_key,
        'region_name': 'us-east-1'
    }

    if session_token:
        session_kwargs['aws_session_token'] = session_token
        print("Using temporary credentials with session token")
    else:
        print("Using permanent access keys")

    session = boto3.Session(**session_kwargs)
    sts = session.client('sts')

    print("\nCalling AWS STS GetCallerIdentity...")
    identity = sts.get_caller_identity()

    print("\n" + "=" * 80)
    print("✅✅✅ SUCCESS! Your access keys work! ✅✅✅")
    print("=" * 80)
    print(f"\n📊 Identity:")
    print(f"  Account: {identity['Account']}")
    print(f"  ARN: {identity['Arn']}")
    print(f"  User ID: {identity['UserId']}")

    # Now test EC2 to see if permissions are the issue
    print("\n🔐 Testing EC2 DescribeSnapshots permission:")
    ec2 = session.client('ec2', region_name='us-east-1')
    try:
        response = ec2.describe_snapshots(OwnerIds=['self'], MaxResults=1)
        print(f"  ✅ SUCCESS! Can list snapshots")
    except ClientError as e:
        print(f"  ❌ PERMISSION ERROR: {e.response['Error']['Code']}")
        print(f"     {e.response['Error']['Message']}")
        print("\n  Your credentials work BUT you don't have ec2:DescribeSnapshots permission!")

    print("\n" + "=" * 80)
    print("💡 NEXT STEP: If this test passed, the app should work!")
    print("=" * 80)

except ClientError as e:
    error_code = e.response['Error']['Code']
    error_msg = e.response['Error']['Message']

    print("\n" + "=" * 80)
    print(f"❌❌❌ AWS REJECTED YOUR CREDENTIALS ❌❌❌")
    print("=" * 80)
    print(f"\nError Code: {error_code}")
    print(f"Message: {error_msg}")

    print("\n🔧 WHAT THIS MEANS:")

    if error_code == 'InvalidClientTokenId':
        print("""
  Your AWS_ACCESS_KEY_ID is INVALID. This means:

  1. The access key doesn't exist in AWS
  2. It was typed incorrectly (check for typos)
  3. It was deleted from IAM
  4. You're using the wrong AWS account

  HOW TO FIX:
  - Go to AWS Console → IAM → Users → Security Credentials
  - Create a NEW access key
  - Copy the EXACT values (no spaces, no quotes)
  - Paste into .env file
""")

    elif error_code == 'SignatureDoesNotMatch':
        print("""
  Your AWS_SECRET_ACCESS_KEY is WRONG. This means:

  1. The secret key was typed incorrectly
  2. You didn't copy the full secret key
  3. There are hidden characters or spaces

  HOW TO FIX:
  - The secret key should be EXACTLY 40 characters
  - No quotes, no spaces
  - Copy it again from AWS Console
  - Create a new access key if needed
""")

    elif error_code == 'AuthFailure':
        print("""
  AWS cannot validate your credentials. This means:

  1. The credentials are invalid/expired
  2. The access key and secret key don't match
  3. You might be mixing credentials from different users

  HOW TO FIX:
  - Generate FRESH credentials from AWS Console
  - Make sure you copy BOTH the access key AND secret from the SAME key pair
  - Don't mix old and new credentials
""")

    print("\n📝 TO GET NEW CREDENTIALS:")
    print("  1. Go to: https://console.aws.amazon.com/iam/")
    print("  2. Click: Users → Your User → Security credentials")
    print("  3. Click: Create access key")
    print("  4. Copy BOTH values immediately")
    print("  5. Paste into .env (no quotes, no spaces)")

except NoCredentialsError:
    print("\n❌ No credentials found at all!")

except Exception as e:
    print(f"\n❌ Unexpected error: {e}")

print("\n" + "=" * 80)
