import pydantic
import pydantic_settings


class Settings(pydantic_settings.BaseSettings):
    """Runtime config from environment variables.

    BaseSettings default behavior: missing values fail at startup.
    """

    # PostgreSQL Settings
    database_url: pydantic.SecretStr

    # S3 Settings
    s3_endpoint: str
    s3_region: str
    s3_bucket: str
    s3_access_key_id: str
    s3_secret_access_key: pydantic.SecretStr
    s3_use_path_style: bool = False

    # Logging Settings
    log_level: str = "INFO"


settings = Settings()
