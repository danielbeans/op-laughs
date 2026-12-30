"""Create the dev bucket if it is missing. Run by `make up`, dev only."""

import botocore.exceptions
import fastapi

from op_laughs import config
from op_laughs.db import s3

if __name__ == "__main__":
    s3_service = s3.S3Service()
    bucket = config.settings.s3_bucket
    try:
        s3_service.ping()
    except botocore.exceptions.ClientError as e:
        status_code = e.response["ResponseMetadata"]["HTTPStatusCode"]
        if status_code != fastapi.status.HTTP_404_NOT_FOUND:
            raise
        s3_service.get_client().create_bucket(Bucket=bucket)
        print(f"Created bucket {bucket}")
