import logging
import os
from datetime import datetime, timedelta

import pendulum
from airflow.sdk import Variable, dag, task

from src.data_check import get_months_to_process
from src.downloader import download_parquet
from src.uploader import upload_to_s3

OUTPUT_DIR = os.environ["OUTPUT_DIR"]
S3_BUCKET = os.environ["S3_BUCKET"]
S3_PREFIX = os.getenv("S3_PREFIX") or "raw/nyc_taxi/yellow"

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
            Variable.get("last_checked", default="2009-01-01T00:00:00+00:00")
        )
        return get_months_to_process(url_template, last_checked)

    @task(max_active_tis_per_dagrun=2)
    def download_file(url: str, output_dir: str) -> str:
        return download_parquet(url, output_dir)

    @task(max_active_tis_per_dagrun=2)
    def upload_file(file_path: str, bucket: str, prefix: str) -> None:
        upload_to_s3(file_path, bucket, prefix)

        # Delete file after uploading
        try:
            os.unlink(file_path)
            logger.debug(f"Deleted file {file_path}")
        except FileNotFoundError:
            pass

    @task
    def update_last_checked(months: list[tuple[str, datetime]]) -> None:
        max_date = max(modified for _, modified in months)
        Variable.set("last_checked", max_date.isoformat())

    months = get_months()
    downloads = download_file.partial(output_dir=OUTPUT_DIR).expand(
        url=months.map(lambda m: m[0])
    )
    uploads = upload_file.partial(bucket=S3_BUCKET, prefix=S3_PREFIX).expand(
        file_path=downloads
    )
    uploads >> update_last_checked(months)


nyc_taxi_data_pipeline()
