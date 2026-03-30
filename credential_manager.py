"""
Credential Manager - Handle reading, writing, and deleting AWS credentials in .env file
"""
import os
from typing import Dict, Optional, Tuple
import logging

logger = logging.getLogger(__name__)


class CredentialManager:
    """Manages AWS credentials in .env file"""

    def __init__(self, env_file: str = '.env'):
        self.env_file = env_file

    def read_credentials(self) -> Dict[str, str]:
        """
        Read current credentials from .env file

        Returns:
            Dictionary with credential keys and values
        """
        credentials = {
            'AWS_PROFILE': '',
            'AWS_ACCESS_KEY_ID': '',
            'AWS_SECRET_ACCESS_KEY': '',
            'AWS_SESSION_TOKEN': ''
        }

        if not os.path.exists(self.env_file):
            return credentials

        try:
            with open(self.env_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    # Skip comments and empty lines
                    if not line or line.startswith('#'):
                        continue

                    # Parse key=value
                    if '=' in line:
                        key, value = line.split('=', 1)
                        key = key.strip()
                        value = value.strip()

                        if key in credentials:
                            credentials[key] = value

            return credentials
        except Exception as e:
            logger.error(f"Error reading credentials: {e}")
            return credentials

    def save_credentials(self, credential_type: str, **kwargs) -> Tuple[bool, str]:
        """
        Save credentials to .env file

        Args:
            credential_type: 'profile', 'access_keys', or 'temporary'
            **kwargs: Credential values

        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            # Validate inputs
            if credential_type == 'profile':
                if not kwargs.get('profile_name'):
                    return False, "Profile name is required"

                content = f"""# AWS Credentials Configuration
# Managed by AWS Snapshot Manager

AWS_PROFILE={kwargs['profile_name']}

# Access keys are commented out when using profile
# AWS_ACCESS_KEY_ID=
# AWS_SECRET_ACCESS_KEY=
"""

            elif credential_type == 'access_keys':
                access_key = kwargs.get('access_key', '').strip()
                secret_key = kwargs.get('secret_key', '').strip()

                if not access_key or not secret_key:
                    return False, "Both Access Key ID and Secret Access Key are required"

                # Validate format
                if not access_key.startswith('AKIA') and not access_key.startswith('ASIA'):
                    return False, "Access Key ID should start with AKIA or ASIA"

                if len(secret_key) != 40:
                    return False, f"Secret Access Key should be 40 characters (got {len(secret_key)})"

                content = f"""# AWS Credentials Configuration
# Managed by AWS Snapshot Manager

# Profile is commented out when using access keys
# AWS_PROFILE=

AWS_ACCESS_KEY_ID={access_key}
AWS_SECRET_ACCESS_KEY={secret_key}
"""

            elif credential_type == 'temporary':
                access_key = kwargs.get('access_key', '').strip()
                secret_key = kwargs.get('secret_key', '').strip()
                session_token = kwargs.get('session_token', '').strip()

                if not access_key or not secret_key or not session_token:
                    return False, "Access Key, Secret Key, and Session Token are all required"

                if not access_key.startswith('ASIA'):
                    return False, "Temporary credentials should start with ASIA"

                content = f"""# AWS Credentials Configuration
# Managed by AWS Snapshot Manager
# Temporary credentials (will expire)

# Profile is commented out when using temporary credentials
# AWS_PROFILE=

AWS_ACCESS_KEY_ID={access_key}
AWS_SECRET_ACCESS_KEY={secret_key}
AWS_SESSION_TOKEN={session_token}
"""
            else:
                return False, f"Unknown credential type: {credential_type}"

            # Write to file
            with open(self.env_file, 'w') as f:
                f.write(content)

            logger.info(f"Saved {credential_type} credentials to {self.env_file}")
            return True, "Credentials saved successfully!"

        except Exception as e:
            logger.error(f"Error saving credentials: {e}")
            return False, f"Error saving credentials: {str(e)}"

    def delete_credentials(self) -> Tuple[bool, str]:
        """
        Delete all credentials from .env file

        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            if not os.path.exists(self.env_file):
                return True, "No credentials file to delete"

            # Create empty .env file
            with open(self.env_file, 'w') as f:
                f.write("""# AWS Credentials Configuration
# Managed by AWS Snapshot Manager
# No credentials configured - add them using the UI

# AWS_PROFILE=
# AWS_ACCESS_KEY_ID=
# AWS_SECRET_ACCESS_KEY=
""")

            logger.info("Deleted credentials from .env file")
            return True, "Credentials deleted successfully!"

        except Exception as e:
            logger.error(f"Error deleting credentials: {e}")
            return False, f"Error deleting credentials: {str(e)}"

    def test_credentials(self) -> Tuple[bool, str, Optional[Dict]]:
        """
        Test if current credentials work with AWS

        Returns:
            Tuple of (success: bool, message: str, identity: Dict or None)
        """
        try:
            import boto3
            from botocore.exceptions import ClientError, NoCredentialsError

            # Reload environment variables
            from dotenv import load_dotenv
            load_dotenv(override=True)

            # Try to get caller identity
            sts = boto3.client('sts', region_name='us-east-1')
            identity = sts.get_caller_identity()

            return True, "Credentials are valid!", {
                'Account': identity['Account'],
                'Arn': identity['Arn'],
                'UserId': identity['UserId']
            }

        except NoCredentialsError:
            return False, "No credentials found", None
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_msg = e.response['Error']['Message']
            return False, f"{error_code}: {error_msg}", None
        except Exception as e:
            return False, f"Error testing credentials: {str(e)}", None

    def get_credential_type(self) -> str:
        """
        Determine which type of credentials are currently configured

        Returns:
            'profile', 'access_keys', 'temporary', or 'none'
        """
        creds = self.read_credentials()

        if creds['AWS_PROFILE']:
            return 'profile'
        elif creds['AWS_SESSION_TOKEN']:
            return 'temporary'
        elif creds['AWS_ACCESS_KEY_ID']:
            return 'access_keys'
        else:
            return 'none'
