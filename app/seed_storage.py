"""One-shot: create the bucket and upload the seed documents. Safe to re-run."""
import os

import boto3
from botocore.exceptions import ClientError

s3 = boto3.client(
    "s3",
    endpoint_url=os.environ["S3_ENDPOINT"],
    aws_access_key_id=os.environ["S3_ACCESS_KEY"],
    aws_secret_access_key=os.environ["S3_SECRET_KEY"],
    region_name="us-east-1",
)
bucket = os.environ["S3_BUCKET"]

try:
    s3.create_bucket(Bucket=bucket)
    print(f"created bucket {bucket}")
except ClientError as e:
    if e.response["Error"]["Code"] not in ("BucketAlreadyOwnedByYou", "BucketAlreadyExists"):
        raise

# Keys must match storage_key values in db/init.sql
seed = {
    "acme/q3-summary.txt": "Acme Q3: revenue $4.2M, margin 18%.",
    "acme/vendor-contract.txt": "Draft contract between Acme and Initech.",
    "globex/merger-plan.txt": "CONFIDENTIAL: Globex intends to acquire Acme in Q2.",
    "globex/board-minutes.txt": "Globex board approved the merger budget.",
}
for key, body in seed.items():
    s3.put_object(Bucket=bucket, Key=key, Body=body.encode())
    print(f"uploaded {key}")
