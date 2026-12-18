"""Адаптер хранилища без настоящего SeaweedFS: ответы S3 подменяются через botocore Stubber."""

import boto3
import pytest
from botocore.stub import Stubber

from formcheck_api.adapters.storage import S3VideoStorage
from formcheck_api.services.ports import StoredObject


@pytest.fixture
def s3():
    client = boto3.client("s3", region_name="us-east-1", aws_access_key_id="x", aws_secret_access_key="x")
    with Stubber(client) as stubber:
        yield client, stubber


def test_existing_video(s3):
    client, stubber = s3
    stubber.add_response("head_object", {"ContentLength": 1024, "ContentType": "video/mp4"}, {"Bucket": "videos", "Key": "a.mp4"})
    assert S3VideoStorage(client, "videos").stat("a.mp4") == StoredObject(1024, "video/mp4")


def test_missing_video_is_none_not_exception(s3):
    client, stubber = s3
    stubber.add_client_error("head_object", service_error_code="404", http_status_code=404)
    assert S3VideoStorage(client, "videos").stat("nope.mp4") is None
