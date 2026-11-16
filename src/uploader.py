import logging

import boto3

logger = logging.getLogger(__name__)


def upload_to_s3(file_path: str, bucket: str, prefix: str) -> None:
    key = f"{prefix}/{file_path.split('/')[-1]}"

    logger.info(f'Uploading "{file_path}" to s3://{bucket}/{key}')

    try:
        s3 = boto3.client("s3")
        s3.upload_file(file_path, bucket, key)
    except Exception as e:  # noqa: BLE001
        raise RuntimeError(
            f'Failed to upload "{file_path}" to s3://{bucket}/{key}:\n {e}'
        )
