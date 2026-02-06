import os
import boto3
from botocore.config import Config


def upload_file(path, key, account_id, access_key_id, secret_access_key, bucket, public_base_url=None):
    if not all([account_id, access_key_id, secret_access_key, bucket]):
        return None

    endpoint_url = f"https://{account_id}.r2.cloudflarestorage.com"
    s3 = boto3.client(
        's3',
        endpoint_url=endpoint_url,
        aws_access_key_id=access_key_id,
        aws_secret_access_key=secret_access_key,
        config=Config(signature_version='s3v4'),
    )
    s3.upload_file(path, bucket, key)

    if public_base_url:
        return public_base_url.rstrip('/') + '/' + key
    # Fallback: return R2 endpoint URL (may not be public)
    return endpoint_url.rstrip('/') + f"/{bucket}/{key}"
