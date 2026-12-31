import logging

from airflow.providers.google.cloud.hooks.bigquery import BigQueryHook
from google.cloud.bigquery import LoadJobConfig

logger = logging.getLogger(__name__)


def load_to_bigquery(
    file_name: str, bucket: str, prefix: str, project: str, dataset: str
) -> str:
    """Load a monthly file into its own table and fail if file name changed."""

    # Get year and month: yellow_tripdata_2025-01.parquet - 202501
    year_month = file_name.removesuffix(".parquet").split("_")[-1].replace("-", "")

    if not (len(year_month) == 6 and year_month.isdigit()):
        raise ValueError(f'Unexpected file name: "{file_name}"')

    table = f"{project}.{dataset}.yellow_trips_{year_month}"

    logger.info(f'Loading "{file_name}" into {table}')

    try:
        hook = BigQueryHook(gcp_conn_id="google_cloud_default")
        client = hook.get_client(project_id=project)
        load_job = client.load_table_from_uri(
            f"gs://{bucket}/{prefix}/{file_name}",
            table,
            job_config=LoadJobConfig(
                source_format="PARQUET", write_disposition="WRITE_TRUNCATE"
            ),
        )
        load_job.result()
    except Exception as e:  # noqa: BLE001
        raise RuntimeError(f'Failed to load "{file_name}" into BigQuery:\n {e}')

    return year_month
