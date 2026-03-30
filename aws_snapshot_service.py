"""
AWS Snapshot Service - Handles all AWS API interactions for snapshot management
"""
import boto3
from botocore.exceptions import ClientError, NoCredentialsError
from typing import List, Dict, Optional
import logging
from datetime import datetime
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AWSSnapshotService:
    """Service class for managing AWS snapshots across EC2, EBS, and RDS"""

    def __init__(self, region: str, profile: Optional[str] = None):
        """
        Initialize AWS service clients

        Args:
            region: AWS region name
            profile: AWS profile name (optional)
        """
        self.region = region
        self.profile = profile

        session_params = {'region_name': region}

        if profile:
            # Use named AWS profile
            session_params['profile_name'] = profile
        else:
            # Check for explicit credentials in environment
            # Strip whitespace to handle formatting issues
            aws_access_key = os.getenv('AWS_ACCESS_KEY_ID', '').strip()
            aws_secret_key = os.getenv('AWS_SECRET_ACCESS_KEY', '').strip()
            aws_session_token = os.getenv('AWS_SESSION_TOKEN', '').strip()

            if aws_access_key and aws_secret_key:
                # Use explicit credentials from environment
                session_params['aws_access_key_id'] = aws_access_key
                session_params['aws_secret_access_key'] = aws_secret_key

                # Add session token if present (for temporary credentials)
                if aws_session_token:
                    session_params['aws_session_token'] = aws_session_token
                    logger.info("Using temporary AWS credentials from environment variables (with session token)")
                else:
                    logger.info("Using AWS credentials from environment variables")
            else:
                logger.info("Using default AWS credential chain (IAM role, default profile, etc.)")

        try:
            self.session = boto3.Session(**session_params)
            self.ec2_client = self.session.client('ec2')
            self.rds_client = self.session.client('rds')
            logger.info(f"Successfully connected to AWS region: {region}")
        except NoCredentialsError:
            logger.error("AWS credentials not found")
            raise
        except Exception as e:
            logger.error(f"Error initializing AWS clients: {str(e)}")
            raise

    def get_ebs_snapshots(self) -> List[Dict]:
        """
        Get all EBS snapshots owned by the account

        Returns:
            List of snapshot dictionaries
        """
        try:
            response = self.ec2_client.describe_snapshots(OwnerIds=['self'])
            snapshots = []

            for snapshot in response['Snapshots']:
                # Get tags as a dictionary
                tags = {tag['Key']: tag['Value'] for tag in snapshot.get('Tags', [])}
                name = tags.get('Name', 'N/A')

                snapshots.append({
                    'Type': 'EBS',
                    'Snapshot ID': snapshot['SnapshotId'],
                    'Name': name,
                    'Description': snapshot.get('Description', 'N/A'),
                    'Volume ID': snapshot.get('VolumeId', 'N/A'),
                    'Size (GB)': snapshot['VolumeSize'],
                    'State': snapshot['State'],
                    'Start Time': snapshot['StartTime'].strftime('%Y-%m-%d %H:%M:%S'),
                    'Progress': snapshot.get('Progress', 'N/A'),
                    'Region': self.region
                })

            logger.info(f"Retrieved {len(snapshots)} EBS snapshots from {self.region}")
            return snapshots
        except ClientError as e:
            logger.error(f"Error fetching EBS snapshots: {str(e)}")
            return []

    def get_ec2_snapshots(self) -> List[Dict]:
        """
        Get all EC2 AMI snapshots

        Returns:
            List of AMI dictionaries
        """
        try:
            response = self.ec2_client.describe_images(Owners=['self'])
            snapshots = []

            for image in response['Images']:
                # Get tags as a dictionary
                tags = {tag['Key']: tag['Value'] for tag in image.get('Tags', [])}

                # Calculate total size from all block device mappings
                total_size = sum(
                    bdm.get('Ebs', {}).get('VolumeSize', 0)
                    for bdm in image.get('BlockDeviceMappings', [])
                )

                snapshots.append({
                    'Type': 'EC2 AMI',
                    'Image ID': image['ImageId'],
                    'Name': image.get('Name', 'N/A'),
                    'Description': image.get('Description', 'N/A'),
                    'State': image['State'],
                    'Size (GB)': total_size,
                    'Architecture': image.get('Architecture', 'N/A'),
                    'Creation Date': image.get('CreationDate', 'N/A'),
                    'Region': self.region
                })

            logger.info(f"Retrieved {len(snapshots)} EC2 AMIs from {self.region}")
            return snapshots
        except ClientError as e:
            logger.error(f"Error fetching EC2 AMIs: {str(e)}")
            return []

    def get_rds_snapshots(self) -> List[Dict]:
        """
        Get all RDS snapshots

        Returns:
            List of RDS snapshot dictionaries
        """
        try:
            # Get both manual and automatic snapshots
            response = self.rds_client.describe_db_snapshots()
            snapshots = []

            for snapshot in response['DBSnapshots']:
                snapshots.append({
                    'Type': 'RDS',
                    'Snapshot ID': snapshot['DBSnapshotIdentifier'],
                    'DB Instance': snapshot.get('DBInstanceIdentifier', 'N/A'),
                    'Engine': snapshot.get('Engine', 'N/A'),
                    'Engine Version': snapshot.get('EngineVersion', 'N/A'),
                    'Size (GB)': snapshot.get('AllocatedStorage', 0),
                    'Status': snapshot['Status'],
                    'Snapshot Type': snapshot['SnapshotType'],
                    'Creation Time': snapshot['SnapshotCreateTime'].strftime('%Y-%m-%d %H:%M:%S'),
                    'Region': self.region
                })

            logger.info(f"Retrieved {len(snapshots)} RDS snapshots from {self.region}")
            return snapshots
        except ClientError as e:
            logger.error(f"Error fetching RDS snapshots: {str(e)}")
            return []

    def delete_ebs_snapshot(self, snapshot_id: str) -> bool:
        """
        Delete an EBS snapshot

        Args:
            snapshot_id: The snapshot ID to delete

        Returns:
            True if successful, False otherwise
        """
        try:
            self.ec2_client.delete_snapshot(SnapshotId=snapshot_id)
            logger.info(f"Successfully deleted EBS snapshot: {snapshot_id}")
            return True
        except ClientError as e:
            error_code = e.response.get('Error', {}).get('Code', 'Unknown')
            error_message = e.response.get('Error', {}).get('Message', str(e))
            logger.error(f"Error deleting EBS snapshot {snapshot_id}: [{error_code}] {error_message}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error deleting EBS snapshot {snapshot_id}: {str(e)}")
            return False

    def delete_ec2_ami(self, image_id: str) -> bool:
        """
        Delete an EC2 AMI (deregister)

        Args:
            image_id: The AMI ID to delete

        Returns:
            True if successful, False otherwise
        """
        try:
            self.ec2_client.deregister_image(ImageId=image_id)
            logger.info(f"Successfully deregistered EC2 AMI: {image_id}")
            return True
        except ClientError as e:
            error_code = e.response.get('Error', {}).get('Code', 'Unknown')
            error_message = e.response.get('Error', {}).get('Message', str(e))
            logger.error(f"Error deregistering EC2 AMI {image_id}: [{error_code}] {error_message}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error deregistering EC2 AMI {image_id}: {str(e)}")
            return False

    def delete_rds_snapshot(self, snapshot_id: str) -> bool:
        """
        Delete an RDS snapshot

        Args:
            snapshot_id: The snapshot identifier to delete

        Returns:
            True if successful, False otherwise
        """
        try:
            self.rds_client.delete_db_snapshot(DBSnapshotIdentifier=snapshot_id)
            logger.info(f"Successfully deleted RDS snapshot: {snapshot_id}")
            return True
        except ClientError as e:
            error_code = e.response.get('Error', {}).get('Code', 'Unknown')
            error_message = e.response.get('Error', {}).get('Message', str(e))
            logger.error(f"Error deleting RDS snapshot {snapshot_id}: [{error_code}] {error_message}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error deleting RDS snapshot {snapshot_id}: {str(e)}")
            return False

    def restore_ebs_snapshot(self, snapshot_id: str, availability_zone: str,
                            volume_type: str = 'gp3', iops: Optional[int] = None,
                            throughput: Optional[int] = None) -> Optional[str]:
        """
        Restore an EBS snapshot to a new volume

        Args:
            snapshot_id: The snapshot ID to restore
            availability_zone: AZ where volume will be created
            volume_type: Volume type (gp3, gp2, io1, io2, st1, sc1, standard)
            iops: IOPS (for io1, io2, gp3)
            throughput: Throughput in MB/s (for gp3)

        Returns:
            Volume ID if successful, None otherwise
        """
        try:
            params = {
                'SnapshotId': snapshot_id,
                'AvailabilityZone': availability_zone,
                'VolumeType': volume_type
            }

            # Add IOPS if specified and volume type supports it
            if iops and volume_type in ['io1', 'io2', 'gp3']:
                params['Iops'] = iops

            # Add throughput if specified and volume type is gp3
            if throughput and volume_type == 'gp3':
                params['Throughput'] = throughput

            response = self.ec2_client.create_volume(**params)
            volume_id = response['VolumeId']
            logger.info(f"Successfully created volume {volume_id} from snapshot {snapshot_id}")
            return volume_id
        except ClientError as e:
            error_code = e.response.get('Error', {}).get('Code', 'Unknown')
            error_message = e.response.get('Error', {}).get('Message', str(e))
            logger.error(f"Error restoring EBS snapshot {snapshot_id}: [{error_code}] {error_message}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error restoring EBS snapshot {snapshot_id}: {str(e)}")
            return None

    def restore_rds_snapshot(self, snapshot_id: str, db_instance_id: str,
                            db_instance_class: str, db_subnet_group: Optional[str] = None,
                            publicly_accessible: bool = False) -> bool:
        """
        Restore an RDS snapshot to a new DB instance

        Args:
            snapshot_id: The snapshot identifier to restore
            db_instance_id: ID for the new DB instance
            db_instance_class: Instance class (e.g., db.t3.micro, db.m5.large)
            db_subnet_group: DB subnet group name (optional)
            publicly_accessible: Whether DB should be publicly accessible

        Returns:
            True if successful, False otherwise
        """
        try:
            params = {
                'DBSnapshotIdentifier': snapshot_id,
                'DBInstanceIdentifier': db_instance_id,
                'DBInstanceClass': db_instance_class,
                'PubliclyAccessible': publicly_accessible
            }

            if db_subnet_group:
                params['DBSubnetGroupName'] = db_subnet_group

            self.rds_client.restore_db_instance_from_db_snapshot(**params)
            logger.info(f"Successfully initiated restore of RDS snapshot {snapshot_id} to {db_instance_id}")
            return True
        except ClientError as e:
            error_code = e.response.get('Error', {}).get('Code', 'Unknown')
            error_message = e.response.get('Error', {}).get('Message', str(e))
            logger.error(f"Error restoring RDS snapshot {snapshot_id}: [{error_code}] {error_message}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error restoring RDS snapshot {snapshot_id}: {str(e)}")
            return False

    def get_availability_zones(self) -> List[str]:
        """
        Get list of availability zones in the current region

        Returns:
            List of AZ names
        """
        try:
            response = self.ec2_client.describe_availability_zones(
                Filters=[{'Name': 'state', 'Values': ['available']}]
            )
            zones = [az['ZoneName'] for az in response['AvailabilityZones']]
            return sorted(zones)
        except Exception as e:
            logger.error(f"Error fetching availability zones: {str(e)}")
            return []

    @staticmethod
    def get_available_regions() -> List[str]:
        """
        Get list of all available AWS regions

        Returns:
            List of region names
        """
        try:
            ec2 = boto3.client('ec2', region_name='us-east-1')
            response = ec2.describe_regions()
            regions = [region['RegionName'] for region in response['Regions']]
            return sorted(regions)
        except Exception as e:
            logger.error(f"Error fetching regions: {str(e)}")
            # Return common regions as fallback
            return [
                'us-east-1', 'us-east-2', 'us-west-1', 'us-west-2',
                'eu-west-1', 'eu-west-2', 'eu-central-1',
                'ap-south-1', 'ap-southeast-1', 'ap-southeast-2', 'ap-northeast-1'
            ]
