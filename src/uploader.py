import logging

from airflow.providers.google.cloud.hooks.gcs import GCSHook

logger = logging.getLogger(__name__)


def upload_to_gcs(file_path: str, bucket: str, prefix: str) -> str:
    file_name = file_path.split("/")[-1]
    key = f"{prefix}/{file_name}"

    logger.info(f'Uploading "{file_name}" to {bucket}/{key}')

    try:
        hook = GCSHook(gcp_conn_id="google_cloud_default")
        hook.upload(bucket_name=bucket, object_name=key, filename=file_path)
    except Exception as e:  # noqa: BLE001
        raise RuntimeError(f'Failed to upload "{file_name}" to {bucket}/{key}:\n {e}')

    return file_name
