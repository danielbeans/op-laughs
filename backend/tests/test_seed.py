import uuid

import botocore.client
import pytest
import sqlalchemy
from sqlalchemy import orm

from op_laughs import config, models, seed
from op_laughs.db import s3

pytestmark = pytest.mark.integration


def test_seed_catalog__idempotent(session: orm.Session) -> None:
    key_prefix = f"test/{uuid.uuid4().hex}/"
    s3_service = s3.S3_SERVICE
    s3_client = s3_service.get_client()
    bucket = config.settings.s3_bucket
    fixtures = seed.load_fixtures()
    laugh_count = sum(len(character.laughs) for character in fixtures.characters)
    clip_count = sum(
        len(laugh.clips)
        for character in fixtures.characters
        for laugh in character.laughs
    )
    expected = (
        len(fixtures.characters),
        laugh_count,
        clip_count,
        len(fixtures.characters) + clip_count,
    )

    try:
        seed.seed_catalog(session, s3_service, key_prefix=key_prefix)
        first = take_snapshot(session, s3_client, bucket, key_prefix)
        seed.seed_catalog(session, s3_service, key_prefix=key_prefix)
        second = take_snapshot(session, s3_client, bucket, key_prefix)

        assert first == expected
        assert second == first
    finally:
        session.rollback()
        delete_objects_with_prefix(s3_client, bucket, key_prefix)


def take_snapshot(
    session: orm.Session,
    s3_client: botocore.client.BaseClient,
    bucket: str,
    key_prefix: str,
) -> tuple[int, int, int, int]:
    characters = session.scalars(sqlalchemy.select(models.catalog.Character)).all()
    laughs = session.scalars(sqlalchemy.select(models.catalog.Laugh)).all()
    clips = session.scalars(sqlalchemy.select(models.catalog.Clip)).all()
    response = s3_client.list_objects_v2(Bucket=bucket, Prefix=key_prefix)
    object_count = len(response.get("Contents", []))
    return len(characters), len(laughs), len(clips), object_count


def delete_objects_with_prefix(
    s3_client: botocore.client.BaseClient, bucket: str, key_prefix: str
) -> None:
    response = s3_client.list_objects_v2(Bucket=bucket, Prefix=key_prefix)
    for item in response.get("Contents", []):
        s3_client.delete_object(Bucket=bucket, Key=item["Key"])
