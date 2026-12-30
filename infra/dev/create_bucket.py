"""Create the dev bucket if it is missing. Run by `make up`, dev only."""

from botocore.exceptions import ClientError

from op_laughs.config import Settings
from op_laughs.storage import make_s3_client

settings = Settings()
s3 = make_s3_client(settings)
try:
    s3.head_bucket(Bucket=settings.s3_bucket)
except ClientError as error:
    if error.response["ResponseMetadata"]["HTTPStatusCode"] != 404:
        raise
    s3.create_bucket(Bucket=settings.s3_bucket)
    print(f"created bucket {settings.s3_bucket}")
