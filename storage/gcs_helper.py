import os
from google.cloud import storage
from pathlib import Path


def upload_text(bucket_name: str, dest_path: str, content: str):
    client = storage.Client()
    bucket = client.bucket(bucket_name)
    blob = bucket.blob(dest_path)
    blob.upload_from_string(content, content_type='application/json')


def download_text(bucket_name: str, path: str) -> str:
    client = storage.Client()
    bucket = client.bucket(bucket_name)
    blob = bucket.blob(path)
    if not blob.exists():
        raise FileNotFoundError(path)
    return blob.download_as_text(encoding='utf-8')


def list_bucket_prefix(bucket_name: str, prefix: str = ''):
    client = storage.Client()
    bucket = client.bucket(bucket_name)
    return [b.name for b in bucket.list_blobs(prefix=prefix)]
