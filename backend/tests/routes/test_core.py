import pydantic
import pytest
from fastapi import status, testclient

from op_laughs import config, main

# Port 1 refuses connections, so these settings behave like an outage
DOWN_DATABASE = pydantic.SecretStr("postgresql+psycopg://nobody:secret@127.0.0.1:1/no")
DOWN_S3 = "http://127.0.0.1:1"


@pytest.fixture
def outage(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(config.settings, "database_url", DOWN_DATABASE)
    monkeypatch.setattr(config.settings, "s3_endpoint", DOWN_S3)


@pytest.mark.usefixtures("outage")
def test_healthz__dependencies_down() -> None:
    with testclient.TestClient(main.create_app()) as client:
        response = client.get("/healthz")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"status": "ok"}


@pytest.mark.usefixtures("outage")
def test_readyz__dependencies_down() -> None:
    with testclient.TestClient(main.create_app()) as client:
        response = client.get("/readyz")

    assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
    assert response.json() == {"database": False, "storage": False}


@pytest.mark.integration
def test_readyz() -> None:
    with testclient.TestClient(main.create_app()) as client:
        response = client.get("/readyz")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"database": True, "storage": True}


@pytest.mark.integration
@pytest.mark.parametrize(
    "setting,value,expected",
    [
        ("database_url", DOWN_DATABASE, {"database": False, "storage": True}),
        ("s3_endpoint", DOWN_S3, {"database": True, "storage": False}),
    ],
)
def test_readyz__one_dependency_down(
    monkeypatch: pytest.MonkeyPatch,
    setting: str,
    value: str | pydantic.SecretStr,
    expected: dict[str, bool],
) -> None:
    monkeypatch.setattr(config.settings, setting, value)

    with testclient.TestClient(main.create_app()) as client:
        response = client.get("/readyz")

    assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
    assert response.json() == expected
