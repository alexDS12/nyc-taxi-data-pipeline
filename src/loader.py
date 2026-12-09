import logging

from airflow.providers.google.cloud.hooks.bigquery import BigQueryHook
from google.cloud.bigquery import LoadJobConfig

logger = logging.getLogger(__name__)


def load_to_bigquery(
    file_names: list[str], bucket: str, prefix: str, project: str
) -> None:
    logger.info(f"Loading {len(file_names)} files into BigQuery")

    source_uris = [f"gs://{bucket}/{prefix}/{file_name}" for file_name in file_names]

    try:
        hook = BigQueryHook(gcp_conn_id="google_cloud_default")
        hook.create_empty_dataset(
            dataset_id="nyc_taxi", project_id=project, location="US", exists_ok=True
        )

        client = hook.get_client(project_id=project)
        load_job = client.load_table_from_uri(
            source_uris,
            f"{project}.nyc_taxi.yellow_trips",
            job_config=LoadJobConfig(
                source_format="PARQUET", write_disposition="WRITE_APPEND"
            ),
        )
        load_job.result()
    except Exception as e:  # noqa: BLE001
        raise RuntimeError(f"Failed to load into BigQuery:\n {e}")
