import logging

from airflow.providers.google.cloud.transfers.local_to_gcs import (
    LocalFilesystemToGCSOperator,
)

logger = logging.getLogger(__name__)


def upload_to_gcs(file_path: str, bucket: str, prefix: str) -> str:
    file_name = file_path.split("/")[-1]
    key = f"{prefix}/{file_name}"

    logger.info(f'Uploading "{file_name}" to {bucket}/{key}')

    try:
        upload_file = LocalFilesystemToGCSOperator(
            task_id="upload_file",
            src=file_path,
            dst=key,
            bucket=bucket,
            gcp_conn_id="google_cloud_default",
            gzip=False,
        )
        upload_file.execute(context={})
    except Exception as e:  # noqa: BLE001
        raise RuntimeError(f'Failed to upload "{file_name}" to //{bucket}/{key}:\n {e}')

    return file_name
