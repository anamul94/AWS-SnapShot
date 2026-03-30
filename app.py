"""
AWS Snapshot Manager - Streamlit Web UI
Interactive tool for managing AWS EBS, EC2, and RDS snapshots
"""
import streamlit as st
import pandas as pd
from dotenv import load_dotenv
import os
from aws_snapshot_service import AWSSnapshotService
from credential_manager import CredentialManager
from typing import List, Dict
import logging

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="AWS Snapshot Manager",
    page_icon="☁️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #FF9900;
        margin-bottom: 1rem;
    }
    .snapshot-info {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .success-message {
        color: #28a745;
        font-weight: bold;
    }
    .error-message {
        color: #dc3545;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """Initialize session state variables"""
    if 'snapshots_loaded' not in st.session_state:
        st.session_state.snapshots_loaded = False
    if 'ebs_snapshots' not in st.session_state:
        st.session_state.ebs_snapshots = []
    if 'ec2_snapshots' not in st.session_state:
        st.session_state.ec2_snapshots = []
    if 'rds_snapshots' not in st.session_state:
        st.session_state.rds_snapshots = []
    if 'pending_deletion' not in st.session_state:
        st.session_state.pending_deletion = None
    if 'pending_restore' not in st.session_state:
        st.session_state.pending_restore = None
    if 'selected_region' not in st.session_state:
        st.session_state.selected_region = 'all'
    if 'load_mode' not in st.session_state:
        st.session_state.load_mode = 'all'  # 'all' or 'single'


def load_snapshots(service: AWSSnapshotService):
    """Load snapshots from a single AWS region"""
    with st.spinner(f'🔄 Loading snapshots from {service.region}...'):
        st.session_state.ebs_snapshots = service.get_ebs_snapshots()
        st.session_state.ec2_snapshots = service.get_ec2_snapshots()
        st.session_state.rds_snapshots = service.get_rds_snapshots()
        st.session_state.snapshots_loaded = True
        st.session_state.load_mode = 'single'


def load_all_regions_snapshots(aws_profile: str, regions: List[str]):
    """Load snapshots from all AWS regions"""
    all_ebs = []
    all_ec2 = []
    all_rds = []

    progress_bar = st.progress(0)
    status_text = st.empty()

    for idx, region in enumerate(regions):
        status_text.text(f'🔄 Loading snapshots from {region}... ({idx + 1}/{len(regions)})')

        try:
            service = AWSSnapshotService(region=region, profile=aws_profile)
            all_ebs.extend(service.get_ebs_snapshots())
            all_ec2.extend(service.get_ec2_snapshots())
            all_rds.extend(service.get_rds_snapshots())
        except Exception as e:
            logger.warning(f"Error loading snapshots from {region}: {str(e)}")
            # Continue with other regions even if one fails

        progress_bar.progress((idx + 1) / len(regions))

    progress_bar.empty()
    status_text.empty()

    st.session_state.ebs_snapshots = all_ebs
    st.session_state.ec2_snapshots = all_ec2
    st.session_state.rds_snapshots = all_rds
    st.session_state.snapshots_loaded = True
    st.session_state.load_mode = 'all'


def display_snapshot_table(snapshots: List[Dict], snapshot_type: str, aws_profile: str):
    """Display snapshot table with selection and deletion capabilities"""

    if not snapshots:
        st.info(f"No {snapshot_type} snapshots found.")
        return

    # Convert to DataFrame
    df = pd.DataFrame(snapshots)

    # Region filter (if loaded from all regions)
    if st.session_state.load_mode == 'all' and 'Region' in df.columns:
        available_regions = ['All Regions'] + sorted(df['Region'].unique().tolist())

        # Use cached selected region or default to 'All Regions'
        default_index = 0
        if st.session_state.selected_region != 'all' and st.session_state.selected_region in available_regions:
            default_index = available_regions.index(st.session_state.selected_region)

        selected_filter = st.selectbox(
            "🌍 Filter by Region:",
            options=available_regions,
            index=default_index,
            key=f"region_filter_{snapshot_type}"
        )

        # Cache the selected region
        st.session_state.selected_region = selected_filter

        # Apply filter
        if selected_filter != 'All Regions':
            df = df[df['Region'] == selected_filter]

        st.markdown("---")

    if df.empty:
        st.info(f"No {snapshot_type} snapshots found for the selected region.")
        return

    # Display total count and size
    total_size = df['Size (GB)'].sum() if 'Size (GB)' in df.columns else 0
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Snapshots", len(df))
    with col2:
        st.metric("Total Size", f"{total_size:.2f} GB")
    with col3:
        if st.session_state.load_mode == 'all' and 'Region' in df.columns:
            unique_regions = df['Region'].nunique()
            st.metric("Regions", unique_regions)

    st.markdown("---")

    # Display the dataframe with selection
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        height=400
    )

    # Snapshot selection and deletion
    st.markdown("### 🗑️ Delete Snapshots")

    # Create columns for better layout
    col1, col2 = st.columns([3, 1])

    with col1:
        # Get the appropriate ID column based on snapshot type
        if snapshot_type == "EBS":
            id_column = 'Snapshot ID'
        elif snapshot_type == "EC2 AMI":
            id_column = 'Image ID'
        else:  # RDS
            id_column = 'Snapshot ID'

        # Multi-select for snapshots
        snapshot_ids = df[id_column].tolist()
        selected_snapshots = st.multiselect(
            f"Select {snapshot_type} snapshots to delete:",
            options=snapshot_ids,
            help=f"You can select multiple {snapshot_type} snapshots to delete",
            key=f"multiselect_{snapshot_type}"
        )

    with col2:
        st.write("")  # Spacing
        st.write("")  # Spacing
        if st.button(
            f"🗑️ Delete Selected ({len(selected_snapshots)})",
            type="primary",
            disabled=len(selected_snapshots) == 0,
            key=f"delete_{snapshot_type}"
        ):
            # Get snapshot details including regions
            selected_df = df[df[id_column].isin(selected_snapshots)]

            # Store deletion info in session state
            st.session_state.pending_deletion = {
                'type': snapshot_type,
                'ids': selected_snapshots,
                'id_column': id_column,
                'snapshots_data': selected_df.to_dict('records'),
                'aws_profile': aws_profile
            }

    # Show confirmation dialog if there's a pending deletion for this type
    if (st.session_state.pending_deletion and
        st.session_state.pending_deletion['type'] == snapshot_type):

        pending = st.session_state.pending_deletion
        st.warning(f"⚠️ You are about to delete {len(pending['ids'])} {snapshot_type} snapshot(s)!")

        # Show details of snapshots to be deleted
        selected_df = pd.DataFrame(pending['snapshots_data'])
        st.dataframe(selected_df, use_container_width=True, hide_index=True)

        # Confirmation
        confirm_col1, confirm_col2, confirm_col3 = st.columns([1, 1, 2])
        with confirm_col1:
            if st.button("✅ Confirm Delete", type="primary", key=f"confirm_{snapshot_type}"):
                delete_snapshots(
                    pending['aws_profile'],
                    snapshot_type,
                    pending['snapshots_data']
                )
                st.session_state.pending_deletion = None
                st.rerun()
        with confirm_col2:
            if st.button("❌ Cancel", key=f"cancel_{snapshot_type}"):
                st.session_state.pending_deletion = None
                st.rerun()

    # Restore functionality
    st.markdown("---")
    st.markdown("### 🔄 Restore Snapshots")

    # Single snapshot selection for restore
    restore_col1, restore_col2 = st.columns([3, 1])

    with restore_col1:
        selected_restore_snapshot = st.selectbox(
            f"Select {snapshot_type} snapshot to restore:",
            options=[''] + snapshot_ids,
            help=f"Select a single {snapshot_type} snapshot to restore",
            key=f"restore_select_{snapshot_type}"
        )

    with restore_col2:
        st.write("")  # Spacing
        st.write("")  # Spacing
        if st.button(
            "🔄 Restore",
            type="secondary",
            disabled=selected_restore_snapshot == '',
            key=f"restore_{snapshot_type}"
        ):
            # Get snapshot details
            selected_df = df[df[id_column] == selected_restore_snapshot]
            if not selected_df.empty:
                st.session_state.pending_restore = {
                    'type': snapshot_type,
                    'snapshot_data': selected_df.to_dict('records')[0],
                    'aws_profile': aws_profile
                }

    # Show restore form if there's a pending restore for this type
    if (st.session_state.pending_restore and
        st.session_state.pending_restore['type'] == snapshot_type):

        pending = st.session_state.pending_restore
        snapshot_data = pending['snapshot_data']

        st.info(f"🔄 Restore Configuration for {snapshot_type}")

        # Show snapshot details
        with st.expander("📋 Snapshot Details"):
            st.json(snapshot_data)

        # Restore form based on type
        if snapshot_type == "EBS":
            show_ebs_restore_form(snapshot_data, aws_profile)
        elif snapshot_type == "EC2 AMI":
            show_ec2_restore_info(snapshot_data)
        elif snapshot_type == "RDS":
            show_rds_restore_form(snapshot_data, aws_profile)


def show_ebs_restore_form(snapshot_data: Dict, aws_profile: str):
    """Show EBS snapshot restore form"""
    snapshot_id = snapshot_data['Snapshot ID']
    region = snapshot_data.get('Region', 'us-east-1')

    st.markdown(f"**Restore EBS Snapshot:** `{snapshot_id}`")

    with st.form(key=f"ebs_restore_form_{snapshot_id}"):
        # Get availability zones for the region
        try:
            service = AWSSnapshotService(region=region, profile=aws_profile)
            azs = service.get_availability_zones()
        except Exception as e:
            st.error(f"Error fetching availability zones: {str(e)}")
            azs = []

        availability_zone = st.selectbox(
            "Availability Zone:",
            options=azs if azs else [f"{region}a", f"{region}b", f"{region}c"],
            help="Select the AZ where the volume will be created"
        )

        volume_type = st.selectbox(
            "Volume Type:",
            options=['gp3', 'gp2', 'io1', 'io2', 'st1', 'sc1', 'standard'],
            help="Select volume type (gp3 recommended for most use cases)"
        )

        # Show IOPS input for types that support it
        iops = None
        if volume_type in ['io1', 'io2', 'gp3']:
            iops = st.number_input(
                "IOPS:",
                min_value=100,
                max_value=64000 if volume_type in ['io1', 'io2'] else 16000,
                value=3000,
                help="Provisioned IOPS"
            )

        # Show throughput for gp3
        throughput = None
        if volume_type == 'gp3':
            throughput = st.number_input(
                "Throughput (MB/s):",
                min_value=125,
                max_value=1000,
                value=125,
                help="Throughput in MB/s"
            )

        col1, col2 = st.columns([1, 1])
        with col1:
            submit = st.form_submit_button("✅ Create Volume", type="primary", use_container_width=True)
        with col2:
            cancel = st.form_submit_button("❌ Cancel", use_container_width=True)

        if cancel:
            st.session_state.pending_restore = None
            st.rerun()

        if submit:
            with st.spinner(f"Creating volume from snapshot {snapshot_id}..."):
                volume_id = service.restore_ebs_snapshot(
                    snapshot_id=snapshot_id,
                    availability_zone=availability_zone,
                    volume_type=volume_type,
                    iops=iops,
                    throughput=throughput
                )

                if volume_id:
                    st.success(f"✅ Successfully created volume: {volume_id}")
                    st.info(f"📍 Region: {region}, AZ: {availability_zone}")
                    st.info("💡 The volume is now available. You can attach it to an EC2 instance from the AWS Console.")
                else:
                    st.error("❌ Failed to create volume. Check logs for details.")

                st.session_state.pending_restore = None


def show_ec2_restore_info(snapshot_data: Dict):
    """Show EC2 AMI restore information"""
    image_id = snapshot_data.get('Image ID', 'N/A')
    region = snapshot_data.get('Region', 'us-east-1')

    st.markdown(f"**EC2 AMI:** `{image_id}`")
    st.info("ℹ️ To launch an instance from this AMI, use the AWS Console or CLI:")

    st.code(f"""
# AWS Console
1. Go to EC2 > AMIs in region {region}
2. Select AMI: {image_id}
3. Click "Launch instance from AMI"

# AWS CLI
aws ec2 run-instances \\
    --image-id {image_id} \\
    --instance-type t3.micro \\
    --key-name your-key-pair \\
    --region {region}
    """, language="bash")

    if st.button("✅ Close", key="close_ec2_restore", use_container_width=True):
        st.session_state.pending_restore = None
        st.rerun()


def show_rds_restore_form(snapshot_data: Dict, aws_profile: str):
    """Show RDS snapshot restore form"""
    snapshot_id = snapshot_data['Snapshot ID']
    region = snapshot_data.get('Region', 'us-east-1')

    st.markdown(f"**Restore RDS Snapshot:** `{snapshot_id}`")

    with st.form(key=f"rds_restore_form_{snapshot_id}"):
        db_instance_id = st.text_input(
            "New DB Instance Identifier:",
            value=f"restored-{snapshot_id[:20]}",
            help="Unique identifier for the new DB instance"
        )

        db_instance_class = st.selectbox(
            "DB Instance Class:",
            options=[
                'db.t3.micro', 'db.t3.small', 'db.t3.medium',
                'db.t4g.micro', 'db.t4g.small', 'db.t4g.medium',
                'db.m5.large', 'db.m5.xlarge', 'db.m5.2xlarge',
                'db.r5.large', 'db.r5.xlarge', 'db.r5.2xlarge'
            ],
            help="Instance class for the restored database"
        )

        db_subnet_group = st.text_input(
            "DB Subnet Group (optional):",
            value="",
            help="Leave empty to use default subnet group"
        )

        publicly_accessible = st.checkbox(
            "Publicly Accessible",
            value=False,
            help="Whether the DB instance should be publicly accessible"
        )

        col1, col2 = st.columns([1, 1])
        with col1:
            submit = st.form_submit_button("✅ Restore Database", type="primary", use_container_width=True)
        with col2:
            cancel = st.form_submit_button("❌ Cancel", use_container_width=True)

        if cancel:
            st.session_state.pending_restore = None
            st.rerun()

        if submit:
            if not db_instance_id:
                st.error("Please provide a DB instance identifier")
            else:
                with st.spinner(f"Restoring RDS snapshot {snapshot_id}..."):
                    try:
                        service = AWSSnapshotService(region=region, profile=aws_profile)
                        success = service.restore_rds_snapshot(
                            snapshot_id=snapshot_id,
                            db_instance_id=db_instance_id,
                            db_instance_class=db_instance_class,
                            db_subnet_group=db_subnet_group if db_subnet_group else None,
                            publicly_accessible=publicly_accessible
                        )

                        if success:
                            st.success(f"✅ Successfully initiated restore to DB instance: {db_instance_id}")
                            st.info(f"📍 Region: {region}")
                            st.info("⏳ The restore process may take several minutes. Monitor progress in the RDS Console.")
                        else:
                            st.error("❌ Failed to restore RDS snapshot. Check logs for details.")

                        st.session_state.pending_restore = None
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")


def delete_snapshots(aws_profile: str, snapshot_type: str, snapshots_data: List[Dict]):
    """Delete selected snapshots"""
    success_count = 0
    failed_count = 0
    failed_snapshots = []

    progress_bar = st.progress(0)
    status_text = st.empty()

    for idx, snapshot in enumerate(snapshots_data):
        # Get snapshot ID based on type
        if snapshot_type == "EBS":
            snapshot_id = snapshot['Snapshot ID']
        elif snapshot_type == "EC2 AMI":
            snapshot_id = snapshot['Image ID']
        else:  # RDS
            snapshot_id = snapshot['Snapshot ID']

        region = snapshot.get('Region', 'us-east-1')
        status_text.text(f"Deleting {snapshot_id} from {region}... ({idx + 1}/{len(snapshots_data)})")

        # Create service for the snapshot's region
        try:
            service = AWSSnapshotService(region=region, profile=aws_profile)

            # Delete based on type
            if snapshot_type == "EBS":
                success = service.delete_ebs_snapshot(snapshot_id)
            elif snapshot_type == "EC2 AMI":
                success = service.delete_ec2_ami(snapshot_id)
            else:  # RDS
                success = service.delete_rds_snapshot(snapshot_id)

            if success:
                success_count += 1
                logger.info(f"Successfully deleted {snapshot_type} snapshot: {snapshot_id} from {region}")
            else:
                failed_count += 1
                failed_snapshots.append(f"{snapshot_id} ({region})")
                logger.error(f"Failed to delete {snapshot_type} snapshot: {snapshot_id} from {region}")
        except Exception as e:
            failed_count += 1
            failed_snapshots.append(f"{snapshot_id} ({region})")
            logger.error(f"Exception deleting {snapshot_type} snapshot {snapshot_id}: {str(e)}")

        # Update progress
        progress_bar.progress((idx + 1) / len(snapshots_data))

    # Clear progress indicators
    progress_bar.empty()
    status_text.empty()

    # Show results
    if success_count > 0:
        st.success(f"✅ Successfully deleted {success_count} snapshot(s)")
    if failed_count > 0:
        st.error(f"❌ Failed to delete {failed_count} snapshot(s)")
        with st.expander("View failed snapshots"):
            for snap_id in failed_snapshots:
                st.text(f"- {snap_id}")
            st.info("💡 Check IAM permissions or CloudWatch logs for details")

    # Reload snapshots based on load mode
    if st.session_state.load_mode == 'all':
        available_regions = AWSSnapshotService.get_available_regions()
        with st.spinner("🔄 Reloading snapshots from all regions..."):
            load_all_regions_snapshots(aws_profile, available_regions)
    else:
        # Reload from single region
        region = snapshots_data[0].get('Region', 'us-east-1')
        service = AWSSnapshotService(region=region, profile=aws_profile)
        with st.spinner(f"🔄 Reloading snapshots from {region}..."):
            load_snapshots(service)


def show_credential_config():
    """Show credential configuration UI"""
    cred_manager = CredentialManager()

    st.sidebar.markdown("---")

    # Check credential status for expander label
    cred_type = cred_manager.get_credential_type()

    if cred_type == 'none':
        expander_label = "🔑 Configure AWS Credentials ⚠️"
    else:
        expander_label = "🔑 AWS Credentials ✅"

    with st.sidebar.expander(expander_label, expanded=False):
        st.markdown("### AWS Credentials")

        # Show current credentials (masked)
        current_creds = cred_manager.read_credentials()

        if cred_type != 'none':
            st.success(f"**Status:** {cred_type.replace('_', ' ').title()}")

            # Show current values (masked)
            if cred_type == 'profile':
                st.info(f"📝 Profile: `{current_creds['AWS_PROFILE']}`")
            elif cred_type in ['access_keys', 'temporary']:
                st.info(f"🔑 Access Key: `{current_creds['AWS_ACCESS_KEY_ID'][:10]}...`")

            st.markdown("---")

            # Action buttons in columns
            col1, col2 = st.columns(2)

            with col1:
                # Test button
                if st.button("🧪 Test", key="test_creds", use_container_width=True):
                    with st.spinner("Testing..."):
                        success, message, identity = cred_manager.test_credentials()
                        if success:
                            st.success("✅ Valid!")
                            st.json(identity)
                        else:
                            st.error(message)

            with col2:
                # Delete button
                if st.button("🗑️ Delete", key="delete_creds", use_container_width=True):
                    success, message = cred_manager.delete_credentials()
                    if success:
                        st.success(message)
                        st.info("🔄 Refresh page (F5)")
                    else:
                        st.error(message)

            st.markdown("---")
        else:
            st.warning("⚠️ No credentials configured")
            st.markdown("---")

        # Credential input form
        st.markdown("### Add/Update Credentials")

        credential_method = st.radio(
            "Choose credential method:",
            options=["AWS Profile", "Access Keys"],
            key="cred_method"
        )

        if credential_method == "AWS Profile":
            with st.form("profile_form"):
                st.markdown("**AWS CLI Profile**")
                st.info("Use an existing AWS CLI profile from ~/.aws/credentials")

                profile_name = st.text_input(
                    "Profile Name:",
                    value="default",
                    help="Name of the profile in your AWS credentials file"
                )

                submit = st.form_submit_button("💾 Save Profile", use_container_width=True)

                if submit:
                    if profile_name:
                        success, message = cred_manager.save_credentials('profile', profile_name=profile_name)
                        if success:
                            st.success(message)
                            st.info("🔄 Please refresh the page to reload")
                        else:
                            st.error(message)
                    else:
                        st.error("Profile name is required")

        elif credential_method == "Access Keys":
            with st.form("access_keys_form"):
                st.markdown("**AWS Access Keys**")
                st.warning("⚠️ Permanent credentials from IAM user")

                access_key = st.text_input(
                    "Access Key ID:",
                    help="Should start with AKIA (20 characters)",
                    placeholder="AKIAIOSFODNN7EXAMPLE"
                )

                secret_key = st.text_input(
                    "Secret Access Key:",
                    type="password",
                    help="40 character secret key",
                    placeholder="wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"
                )

                st.markdown("**⚠️ Important:** No quotes, no spaces!")

                submit = st.form_submit_button("💾 Save Access Keys", use_container_width=True)

                if submit:
                    if access_key and secret_key:
                        success, message = cred_manager.save_credentials(
                            'access_keys',
                            access_key=access_key,
                            secret_key=secret_key
                        )
                        if success:
                            st.success(message)
                            st.info("🔄 Please refresh the page to reload")
                        else:
                            st.error(message)
                    else:
                        st.error("Both Access Key and Secret Key are required")


def main():
    """Main application"""
    initialize_session_state()

    # Header
    st.markdown('<div class="main-header">☁️ AWS Snapshot Manager</div>', unsafe_allow_html=True)
    st.markdown("Manage your AWS EBS, EC2 AMI, and RDS snapshots across multiple regions")

    # Sidebar configuration
    st.sidebar.header("⚙️ Configuration")

    # Show credential configuration UI
    show_credential_config()

    # Reload environment variables (in case they were just saved)
    from dotenv import load_dotenv
    load_dotenv(override=True)

    # Get AWS profile from environment (needed for API calls)
    aws_profile = os.getenv('AWS_PROFILE', None)

    # Load mode selection
    st.sidebar.markdown("---")
    st.sidebar.subheader("🌍 Region Selection")

    load_mode = st.sidebar.radio(
        "Load Mode:",
        options=["All Regions", "Single Region"],
        index=0 if st.session_state.load_mode == 'all' else 1,
        key="load_mode_radio",
        help="Load snapshots from all regions or a specific region"
    )

    selected_region = None
    if load_mode == "Single Region":
        try:
            available_regions = AWSSnapshotService.get_available_regions()

            # Use cached region or default to us-east-1
            default_index = 0
            if (st.session_state.selected_region != 'all' and
                st.session_state.selected_region in available_regions):
                default_index = available_regions.index(st.session_state.selected_region)
            elif 'us-east-1' in available_regions:
                default_index = available_regions.index('us-east-1')

            selected_region = st.sidebar.selectbox(
                "Select AWS Region:",
                options=available_regions,
                index=default_index,
                key="region_selector"
            )
            # Cache the selected region
            st.session_state.selected_region = selected_region
        except Exception as e:
            st.sidebar.error(f"Error loading regions: {str(e)}")
            return

    # Load snapshots button
    st.sidebar.markdown("---")
    if st.sidebar.button("🔄 Load Snapshots", type="primary", use_container_width=True, key="load_snapshots_btn"):
        try:
            if load_mode == "All Regions":
                available_regions = AWSSnapshotService.get_available_regions()
                load_all_regions_snapshots(aws_profile, available_regions)
                st.sidebar.success(f"✅ Snapshots loaded from {len(available_regions)} regions!")
            else:
                service = AWSSnapshotService(region=selected_region, profile=aws_profile)
                load_snapshots(service)
                st.sidebar.success(f"✅ Snapshots loaded from {selected_region}!")
        except Exception as e:
            st.sidebar.error(f"❌ Error: {str(e)}")
            logger.error(f"Error loading snapshots: {str(e)}")
            return

    # Refresh button
    if st.session_state.snapshots_loaded:
        # Show current load info
        st.sidebar.markdown("---")
        st.sidebar.subheader("📊 Current Data")
        if st.session_state.load_mode == 'all':
            st.sidebar.info("🌐 Loaded from all regions")
        else:
            cached_region = st.session_state.selected_region if st.session_state.selected_region != 'all' else 'N/A'
            st.sidebar.info(f"📍 Loaded from {cached_region}")

        total_snapshots = (len(st.session_state.ebs_snapshots) +
                          len(st.session_state.ec2_snapshots) +
                          len(st.session_state.rds_snapshots))
        st.sidebar.metric("Total Snapshots", total_snapshots)

        st.sidebar.markdown("---")
        if st.sidebar.button("🔃 Refresh Data", use_container_width=True, key="refresh_data_btn"):
            try:
                if st.session_state.load_mode == 'all':
                    available_regions = AWSSnapshotService.get_available_regions()
                    load_all_regions_snapshots(aws_profile, available_regions)
                else:
                    # Use cached region for single region mode
                    region = st.session_state.selected_region if st.session_state.selected_region != 'all' else 'us-east-1'
                    service = AWSSnapshotService(region=region, profile=aws_profile)
                    load_snapshots(service)
                st.rerun()
            except Exception as e:
                st.sidebar.error(f"❌ Error: {str(e)}")
                return

    # Main content
    if not st.session_state.snapshots_loaded:
        st.info("👆 Click 'Load Snapshots' to begin")

        # Show instructions
        with st.expander("📖 How to use this tool"):
            st.markdown("""
            ### Getting Started
            1. **Configure AWS Credentials**: Make sure your `.env` file is set up with AWS credentials
            2. **Select Load Mode**: Choose "All Regions" (recommended) or "Single Region"
            3. **Load Snapshots**: Click the 'Load Snapshots' button
            4. **Filter by Region**: Use the region filter dropdown in each tab to focus on specific regions
            5. **Review Snapshots**: Browse through the tabs to see EBS, EC2 AMI, and RDS snapshots

            ### Load Modes
            - **All Regions** (Recommended): Loads snapshots from all AWS regions at once. You can then filter by region in the UI.
            - **Single Region**: Loads snapshots from only one specific region (faster for large accounts).

            ### Operations

            **Delete Snapshots** 🗑️
            - Select multiple snapshots from the dropdown
            - Click "Delete Selected" button
            - Review snapshot details and confirm deletion
            - Batch deletion supported

            **Restore Snapshots** 🔄
            - Select a single snapshot from the restore dropdown
            - Click "Restore" button
            - Fill in the configuration form:
              - **EBS**: Choose availability zone, volume type, IOPS, throughput
              - **RDS**: Specify instance ID, instance class, subnet group
              - **EC2 AMI**: View launch instructions for AWS Console/CLI
            - Submit to create the new resource

            ### Safety Features
            - ✅ Confirmation required for all critical operations
            - ✅ Shows snapshot details before deletion/restore
            - ✅ Progress tracking for batch operations
            - ✅ Automatic data refresh after operations
            - ✅ Region information preserved for multi-region operations
            - ✅ Configurable restore parameters with sensible defaults

            ### Tips
            - Use "All Regions" mode for a complete overview of all snapshots
            - Use the region filter dropdown to focus on specific regions
            - Use the dataframe filters and sorting to find specific snapshots
            - You can select multiple snapshots for batch deletion
            - Restore creates NEW resources (doesn't overwrite existing ones)
            - Your region selection is cached and persists across refreshes
            - Check AWS Console for restore progress (especially RDS)
            """)
        return

    # Display snapshots in tabs
    try:
        tab1, tab2, tab3 = st.tabs(["💾 EBS Snapshots", "🖥️ EC2 AMIs", "🗄️ RDS Snapshots"])

        with tab1:
            st.header("💾 EBS Volume Snapshots")
            display_snapshot_table(
                st.session_state.ebs_snapshots,
                "EBS",
                aws_profile
            )

        with tab2:
            st.header("🖥️ EC2 AMI Snapshots")
            display_snapshot_table(
                st.session_state.ec2_snapshots,
                "EC2 AMI",
                aws_profile
            )

        with tab3:
            st.header("🗄️ RDS Database Snapshots")
            display_snapshot_table(
                st.session_state.rds_snapshots,
                "RDS",
                aws_profile
            )

    except Exception as e:
        st.error(f"❌ Error: {str(e)}")
        logger.error(f"Error in main display: {str(e)}")


if __name__ == "__main__":
    main()
