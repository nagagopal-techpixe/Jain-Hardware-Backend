import os
import boto3
from botocore.exceptions import ClientError
from pathlib import Path
from tqdm import tqdm

def upload_folder_to_bucket(
    region_name='fra1',
    endpoint_url='https://jain-hardware.fra1.digitaloceanspaces.com'
):
    # Initialize the S3/DO Spaces client
    s3_client = boto3.client(
        's3',
        aws_access_key_id="DO00YADGMQJ273T3DMWM",
        aws_secret_access_key="WmKanuHoYbiUwjzjXsKO+IHXwNHjJh8RRJ4Skbp7eao",
        region_name=region_name,
        endpoint_url=endpoint_url
    )

    # Get list of all files in the folder
    local_folder = Path("/home/vijayjangra/Documents/media/media")
    all_files = list(local_folder.rglob('*'))
    files_to_upload = [f for f in all_files if f.is_file()]

    print(f"Found {len(files_to_upload)} files to upload")

    # Upload each file with progress bar
    for file_path in tqdm(files_to_upload, desc="Uploading files"):
        try:
            # Calculate the relative path for the S3 key
            relative_path = file_path.relative_to(local_folder)
            s3_key = f"media/{relative_path}"

            # Upload file with public-read access
            s3_client.upload_file(
                str(file_path),
                "jain-hardware",
                str(s3_key),
                ExtraArgs={'ACL': 'public-read'}
            )

        except ClientError as e:
            print(f"Error uploading {file_path}: {e}")
        except Exception as e:
            print(f"Unexpected error with {file_path}: {e}")

if __name__ == "__main__":
    # Configuration

    # Run the upload
    upload_folder_to_bucket(
    )