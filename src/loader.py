import logging

from airflow.providers.google.cloud.transfers.gcs_to_bigquery import (
    GCSToBigQueryOperator,
)
from airflow.sdk import get_current_context

logger = logging.getLogger(__name__)


def load_to_bigquery(file_names: str, bucket: str, prefix: str, project: str) -> None:
    logger.info(f'Loading {len(file_names)} files into BigQuery')

    source_objects = [
        f"{prefix}/{file_name}" for file_name in file_names
    ]

    try:
        load_file = GCSToBigQueryOperator(
            task_id="load_file",
            bucket=bucket,
            source_objects=source_objects,
            destination_project_dataset_table=f"{project}.nyc_taxi.yellow_trip",
            source_format="PARQUET",
            write_disposition="WRITE_TRUNCATE",
            gcp_conn_id="google_cloud_default",
        )
        load_file.execute(get_current_context())
    except Exception as e:  # noqa: BLE001
        raise RuntimeError(f'Failed to load into BigQuery:\n {e}')
