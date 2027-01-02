import logging

from airflow.providers.google.cloud.hooks.bigquery import BigQueryHook
from google.cloud.bigquery import LoadJobConfig, SchemaField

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


def load_zones_to_bigquery(
    file_name: str, bucket: str, prefix: str, project: str, dataset: str
) -> None:
    """Load the taxi zone lookup table."""

    table = f"{project}.{dataset}.taxi_zone_lookup"

    logger.info(f'Loading "{file_name}" into {table}')

    try:
        hook = BigQueryHook(gcp_conn_id="google_cloud_default")
        client = hook.get_client(project_id=project)
        load_job = client.load_table_from_uri(
            f"gs://{bucket}/{prefix}/{file_name}",
            table,
            job_config=LoadJobConfig(
                source_format="CSV",
                write_disposition="WRITE_TRUNCATE",
                skip_leading_rows=1,
                schema=[
                    SchemaField("location_id", "INTEGER"),
                    SchemaField("borough", "STRING"),
                    SchemaField("zone", "STRING"),
                    SchemaField("service_zone", "STRING"),
                ],
            ),
        )
        load_job.result()
    except Exception as e:  # noqa: BLE001
        raise RuntimeError(f'Failed to load "{file_name}" into BigQuery:\n {e}')
