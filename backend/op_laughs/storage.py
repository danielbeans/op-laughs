import boto3
from botocore.client import BaseClient
from botocore.config import Config

from op_laughs.config import Settings

MEDIA_URL_SECONDS = 3600


def make_s3_client(settings: Settings) -> BaseClient:
    addressing_style = "path" if settings.s3_use_path_style else "virtual"
    return boto3.client(
        "s3",
        endpoint_url=settings.s3_endpoint,
        region_name=settings.s3_region,
        aws_access_key_id=settings.s3_access_key_id,
        aws_secret_access_key=settings.s3_secret_access_key.get_secret_value(),
        config=Config(
            signature_version="s3v4",
            s3={"addressing_style": addressing_style},
            # Not every S3-compatible store supports the SDK's default checksums.
            request_checksum_calculation="when_required",
            response_checksum_validation="when_required",
            connect_timeout=3,
            read_timeout=10,
            retries={"total_max_attempts": 2},
        ),
    )


def presign_get(s3: BaseClient, bucket: str, key: str) -> str:
    return s3.generate_presigned_url(
        "get_object",
        Params={"Bucket": bucket, "Key": key},
        ExpiresIn=MEDIA_URL_SECONDS,
    )
