"""Клиент объектного хранилища (SeaweedFS, S3 API)."""

from botocore.exceptions import ClientError

from formcheck_api.services.ports import StoredObject

_MISSING_CODES = {"404", "NoSuchKey", "NotFound"}


class S3VideoStorage:
    def __init__(self, client, bucket: str) -> None:
        self._client = client
        self._bucket = bucket

    def stat(self, key: str) -> StoredObject | None:
        try:
            head = self._client.head_object(Bucket=self._bucket, Key=key)
        except ClientError as exc:
            if exc.response["Error"]["Code"] in _MISSING_CODES:
                return None
            raise
        return StoredObject(size_bytes=head["ContentLength"], content_type=head.get("ContentType", ""))
