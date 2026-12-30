from uuid import uuid4

import httpx2
import pytest

from op_laughs.catalog.models import Character, Clip, Laugh
from op_laughs.config import Settings
from op_laughs.storage import make_s3_client

pytestmark = pytest.mark.integration


@pytest.fixture
def laughs(session) -> None:
    luffy = Character(slug="monkey-d-luffy", name="Monkey D. Luffy")
    teach = Character(slug="marshall-d-teach", name="Marshall D. Teach")
    session.add_all(
        [
            Laugh(character=luffy, romanized="Shishishi", japanese="ししし"),
            Laugh(character=teach, romanized="Zehahaha", japanese="ゼハハハ"),
            Laugh(character=teach, romanized="100% Zeha"),
        ]
    )
    session.commit()


def test_empty_catalog(client):
    assert client.get("/api/v1/characters").json() == []
    assert client.get("/api/v1/laughs").json() == []
    assert client.get("/api/v1/laughs?q=shi&character=nobody").json() == []


def test_unknown_character_is_404(client):
    response = client.get("/api/v1/characters/nobody")
    assert response.status_code == 404
    assert response.json() == {"detail": "Character not found"}


@pytest.mark.parametrize("query", ["q=" + "x" * 101, "q=%00", "character=%00"])
def test_invalid_filter_uses_the_error_shape(client, query):
    response = client.get(f"/api/v1/laughs?{query}")
    assert response.status_code == 422
    assert isinstance(response.json()["detail"], str)


@pytest.mark.usefixtures("laughs")
@pytest.mark.parametrize(
    ("query", "expected"),
    [
        ("", ["100% Zeha", "Zehahaha", "Shishishi"]),
        ("q=SHISHI", ["Shishishi"]),
        ("q=ゼハ", ["Zehahaha"]),
        ("q=luffy", ["Shishishi"]),
        ("q=%20zeha%20", ["100% Zeha", "Zehahaha"]),
        ("q=%25", ["100% Zeha"]),
        ("q=_", []),
        ("character=monkey-d-luffy", ["Shishishi"]),
        ("character=monkey-d-luffy&q=zeha", []),
    ],
)
def test_laugh_filters(client, query, expected):
    response = client.get(f"/api/v1/laughs?{query}")
    assert [laugh["romanized"] for laugh in response.json()] == expected


def test_media_urls_load_from_storage(client, session):
    settings = Settings()
    s3 = make_s3_client(settings)
    key = f"test/{uuid4()}"
    clip = Clip(
        object_key=key,
        content_type="audio/mpeg",
        duration_ms=1500,
        source="episode",
        source_number=4,
        timestamp_ms=61000,
    )
    luffy = Character(slug="monkey-d-luffy", name="Monkey D. Luffy", portrait_key=key)
    session.add(Laugh(character=luffy, romanized="Shishishi", clips=[clip]))
    session.commit()

    character = client.get("/api/v1/characters/monkey-d-luffy").json()
    [laugh] = client.get("/api/v1/laughs").json()
    [clip_out] = laugh["clips"]
    s3.put_object(Bucket=settings.s3_bucket, Key=key, Body=b"media")
    try:
        assert httpx2.get(character["portrait_url"]).content == b"media"
        assert httpx2.get(clip_out.pop("url")).content == b"media"
    finally:
        s3.delete_object(Bucket=settings.s3_bucket, Key=key)
    assert clip_out == {
        "content_type": "audio/mpeg",
        "duration_ms": 1500,
        "source": "episode",
        "source_number": 4,
        "timestamp_ms": 61000,
    }
