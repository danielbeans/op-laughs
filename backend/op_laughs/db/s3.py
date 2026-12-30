import boto3
import botocore.client
import botocore.config

from op_laughs import config

MEDIA_URL_SECONDS = 3600


class S3Service:
    """Service for interacting with S3-compatible object storage."""

    def __init__(self) -> None:
        self._client: botocore.client.BaseClient | None = None

    def get_client(self) -> botocore.client.BaseClient:
        if self._client is None:
            settings = config.settings
            addressing_style = "path" if settings.s3_use_path_style else "virtual"
            self._client = boto3.client(
                "s3",
                endpoint_url=settings.s3_endpoint,
                region_name=settings.s3_region,
                aws_access_key_id=settings.s3_access_key_id,
                aws_secret_access_key=settings.s3_secret_access_key.get_secret_value(),
                config=botocore.config.Config(
                    signature_version="s3v4",
                    s3={"addressing_style": addressing_style},
                    # Not every S3-compatible store supports the SDK's default checksums
                    request_checksum_calculation="when_required",
                    response_checksum_validation="when_required",
                    connect_timeout=3,
                    read_timeout=10,
                    retries={"total_max_attempts": 2},
                ),
            )
        return self._client

    def ping(self) -> None:
        self.get_client().head_bucket(Bucket=config.settings.s3_bucket)

    def get_media_url(self, key: str) -> str:
        """Create a temporary URL the browser can load the object from."""
        return self.get_client().generate_presigned_url(
            "get_object",
            Params={"Bucket": config.settings.s3_bucket, "Key": key},
            ExpiresIn=MEDIA_URL_SECONDS,
        )

    def close(self) -> None:
        if self._client is not None:
            self._client.close()
            self._client = None


S3_SERVICE = S3Service()


def get_s3_service() -> S3Service:
    return S3_SERVICE
