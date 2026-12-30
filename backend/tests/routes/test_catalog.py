import uuid

import httpx2
import pytest
from fastapi import status, testclient
from sqlalchemy import orm

from op_laughs import config, models
from op_laughs.db import s3

pytestmark = pytest.mark.integration


@pytest.fixture
def sample_laughs(session: orm.Session) -> None:
    luffy = models.catalog.Character(slug="monkey-d-luffy", name="Monkey D. Luffy")
    teach = models.catalog.Character(slug="marshall-d-teach", name="Marshall D. Teach")
    session.add_all(
        [
            models.catalog.Laugh(
                character=luffy, romanized="Shishishi", japanese="ししし"
            ),
            models.catalog.Laugh(
                character=teach, romanized="Zehahaha", japanese="ゼハハハ"
            ),
            models.catalog.Laugh(character=teach, romanized="100% Zeha"),
        ]
    )
    session.commit()


@pytest.mark.parametrize(
    "path",
    [
        "/api/v1/characters",
        "/api/v1/laughs",
        "/api/v1/laughs?q=shi&character=nobody",
    ],
)
def test_list__empty_catalog(client: testclient.TestClient, path: str) -> None:
    response = client.get(path)

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == []


def test_get_character__unknown_slug(client: testclient.TestClient) -> None:
    response = client.get("/api/v1/characters/nobody")

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {"detail": "Character not found"}


@pytest.mark.parametrize("query", ["q=" + "x" * 101, "q=%00", "character=%00"])
def test_list_laughs__invalid_filter(client: testclient.TestClient, query: str) -> None:
    response = client.get(f"/api/v1/laughs?{query}")

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert isinstance(response.json()["detail"], str)


@pytest.mark.usefixtures("sample_laughs")
@pytest.mark.parametrize(
    "query,expected",
    [
        ("", ["100% Zeha", "Zehahaha", "Shishishi"]),
        # Spelling or character name
        ("q=SHISHI", ["Shishishi"]),
        ("q=ゼハ", ["Zehahaha"]),
        ("q=luffy", ["Shishishi"]),
        ("q=%20zeha%20", ["100% Zeha", "Zehahaha"]),
        # LIKE wildcards are plain text
        ("q=%25", ["100% Zeha"]),
        ("q=_", []),
        # Character
        ("character=monkey-d-luffy", ["Shishishi"]),
        ("character=monkey-d-luffy&q=zeha", []),
    ],
)
def test_list_laughs__filters(
    client: testclient.TestClient, query: str, expected: list[str]
) -> None:
    response = client.get(f"/api/v1/laughs?{query}")

    assert [laugh["romanized"] for laugh in response.json()] == expected


def test_media_urls_load_from_storage(
    client: testclient.TestClient, session: orm.Session
) -> None:
    key = f"test/{uuid.uuid4()}"
    luffy = models.catalog.Character(
        slug="monkey-d-luffy", name="Monkey D. Luffy", portrait_key=key
    )
    clip = models.catalog.Clip(
        object_key=key,
        content_type="audio/mpeg",
        duration_ms=1500,
        source="episode",
        source_number=4,
        timestamp_ms=61_000,
    )
    session.add(
        models.catalog.Laugh(character=luffy, romanized="Shishishi", clips=[clip])
    )
    session.commit()

    character = client.get("/api/v1/characters/monkey-d-luffy").json()
    [laugh] = client.get("/api/v1/laughs").json()
    [clip_result] = laugh["clips"]

    s3_client = s3.S3_SERVICE.get_client()
    bucket = config.settings.s3_bucket
    s3_client.put_object(Bucket=bucket, Key=key, Body=b"media")
    try:
        assert httpx2.get(character["portrait_url"]).content == b"media"
        assert httpx2.get(clip_result.pop("url")).content == b"media"
    finally:
        s3_client.delete_object(Bucket=bucket, Key=key)
    assert clip_result == {
        "content_type": "audio/mpeg",
        "duration_ms": 1500,
        "source": "episode",
        "source_number": 4,
        "timestamp_ms": 61_000,
    }
