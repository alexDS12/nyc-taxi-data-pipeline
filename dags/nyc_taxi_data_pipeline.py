import json
import logging
import os
from datetime import datetime, timedelta

import pendulum
from airflow.providers.google.cloud.operators.bigquery import (
    BigQueryCreateEmptyDatasetOperator,
)
from airflow.sdk import Variable, dag, task

from src.data_check import get_months_to_process
from src.downloader import download_parquet
from src.loader import load_to_bigquery, load_zones_to_bigquery
from src.uploader import upload_to_gcs

OUTPUT_DIR = os.environ["OUTPUT_DIR"]
GCS_BUCKET = os.environ["GCS_BUCKET"]
GCS_PREFIX = os.getenv("GCS_PREFIX") or "raw/nyc_taxi/yellow"
ZONES_PREFIX = os.getenv("ZONES_PREFIX") or "raw/nyc_taxi/zones"
BIGQUERY_PROJECT = os.environ["BIGQUERY_PROJECT"]
BIGQUERY_DATASET = os.environ["BIGQUERY_DATASET"]
BIGQUERY_LOCATION = os.getenv("BIGQUERY_LOCATION") or "US"
DBT_DIR = os.getenv("DBT_PROJECT_DIR") or "/opt/airflow/dbt"

logger = logging.getLogger(__name__)


@dag(
    dag_id="nyc_taxi_data_pipeline",
    description="Daily NYC TLC yellow taxi dataset ingestion",
    schedule="0 0 * * *",
    start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
    catchup=False,
    default_args={
        "owner": "data_engineer",
        "retries": 2,
        "retry_delay": timedelta(minutes=10),
    },
)
def nyc_taxi_data_pipeline() -> None:
    @task
    def get_months() -> list[tuple[str, datetime]]:
        url_template = "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_{year}-{month}.parquet"
        last_checked = datetime.fromisoformat(
            Variable.get("last_checked", default="0001-01-01T00:00:00+00:00")
        )
        return get_months_to_process(url_template, last_checked)

    @task(max_active_tis_per_dagrun=2)
    def download_file(url: str, output_dir: str) -> str:
        return download_parquet(url, output_dir)

    @task(max_active_tis_per_dagrun=2)
    def upload_file(file_path: str, bucket: str, prefix: str) -> str:
        file_name = upload_to_gcs(file_path, bucket, prefix)

        # Delete file after uploading
        try:
            os.unlink(file_path)
            logger.debug(f"Deleted file {file_path}")
        except FileNotFoundError:
            pass

        return file_name

    @task(max_active_tis_per_dagrun=2)
    def load_to_warehouse(
        file_name: str, bucket: str, prefix: str, project: str, dataset: str
    ) -> str:
        return load_to_bigquery(file_name, bucket, prefix, project, dataset)

    @task
    def load_zones(
        file_name: str, bucket: str, prefix: str, project: str, dataset: str
    ) -> None:
        load_zones_to_bigquery(file_name, bucket, prefix, project, dataset)

    @task
    def update_last_checked(months: list[tuple[str, datetime]]) -> None:
        max_date = max(modified for _, modified in months)
        Variable.set("last_checked", max_date.isoformat())

    @task.bash
    def dbt_build(loaded_months: list[str]) -> str:
        vars = json.dumps({"months": sorted(loaded_months)})
        return (
            f"dbt deps --project-dir {DBT_DIR} --profiles-dir {DBT_DIR} && "
            f"dbt build --no-partial-parse --project-dir {DBT_DIR} --profiles-dir {DBT_DIR} --vars '{vars}'"
        )

    # Create the necessary dataset. This is only needed the first run
    create_dataset = BigQueryCreateEmptyDatasetOperator(
        task_id="create_dataset",
        dataset_id=BIGQUERY_DATASET,
        project_id=BIGQUERY_PROJECT,
        location=BIGQUERY_LOCATION,
        gcp_conn_id="google_cloud_default",
        if_exists="ignore",
    )

    months = get_months()

    downloads = download_file.partial(output_dir=OUTPUT_DIR).expand(
        url=months.map(lambda m: m[0])
    )

    uploads = upload_file.partial(bucket=GCS_BUCKET, prefix=GCS_PREFIX).expand(
        file_path=downloads
    )

    loaded = load_to_warehouse.partial(
        bucket=GCS_BUCKET,
        prefix=GCS_PREFIX,
        project=BIGQUERY_PROJECT,
        dataset=BIGQUERY_DATASET,
    ).expand(file_name=uploads)

    # Download, upload, and load zones lookup
    zones_download = download_file.override(task_id="download_zone_lookup")(
        url="https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv",
        output_dir=OUTPUT_DIR,
    )

    zones_upload = upload_file.override(task_id="upload_zone_lookup")(
        file_path=zones_download, bucket=GCS_BUCKET, prefix=ZONES_PREFIX
    )

    zones_loaded = load_zones(
        file_name=zones_upload,
        bucket=GCS_BUCKET,
        prefix=ZONES_PREFIX,
        project=BIGQUERY_PROJECT,
        dataset=BIGQUERY_DATASET,
    )

    (
        create_dataset
        >> [loaded, zones_loaded]
        >> dbt_build(loaded)
        >> update_last_checked(months)
    )


nyc_taxi_data_pipeline()
