import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from op_laughs.config import Settings
from op_laughs.main import create_app

# Port 1 refuses connections, so these settings behave like an outage.
DOWN_DATABASE = SecretStr("postgresql+psycopg://nobody:secret@127.0.0.1:1/none")
DOWN_S3 = "http://127.0.0.1:1"


def offline_settings() -> Settings:
    return Settings(
        database_url=DOWN_DATABASE,
        s3_endpoint=DOWN_S3,
        s3_region="us-east-1",
        s3_bucket="none",
        s3_access_key_id="fake",
        s3_secret_access_key=SecretStr("fake"),
        s3_use_path_style=True,
    )


def test_healthz_stays_up_when_dependencies_are_down():
    with TestClient(create_app(offline_settings())) as client:
        response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_readyz_reports_outage_without_leaking_details():
    with TestClient(create_app(offline_settings())) as client:
        response = client.get("/readyz")
    assert response.status_code == 503
    assert response.json() == {"database": False, "storage": False}


@pytest.mark.integration
def test_readyz_with_real_services():
    with TestClient(create_app()) as client:
        response = client.get("/readyz")
    assert response.status_code == 200
    assert response.json() == {"database": True, "storage": True}


@pytest.mark.integration
@pytest.mark.parametrize(
    ("broken", "outage"),
    [
        ("database", {"database_url": DOWN_DATABASE}),
        ("storage", {"s3_endpoint": DOWN_S3}),
    ],
)
def test_readyz_reports_each_dependency_separately(broken, outage):
    settings = Settings().model_copy(update=outage)
    with TestClient(create_app(settings)) as client:
        response = client.get("/readyz")
    assert response.status_code == 503
    assert response.json() == {"database": True, "storage": True} | {broken: False}
