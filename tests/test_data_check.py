from datetime import datetime

import pytest
from requests import RequestException, Response

from src import data_check
from src.utils import parse_date

LAST_MODIFIED = {
    "yellow_tripdata_2026-07.parquet": "Thu, 17 Sep 2026 21:03:03 GMT",
    "yellow_tripdata_2026-08.parquet": "Thu, 01 Oct 2026 13:38:15 GMT",
    "yellow_tripdata_2026-09.parquet": "Thu, 29 Oct 2026 13:56:04 GMT",
    "yellow_tripdata_2026-10.parquet": "Mon, 07 Dec 2026 16:22:08 GMT",
}
URL_TEMPLATE = "https://fakeurl/trip-data/yellow_tripdata_{year}-{month}.parquet"


class MockResponse:
    def __init__(self, content=None, headers=None):
        self.content = content
        self.status_code = 200
        self.headers = headers or {}


class FixedDatetime(datetime):
    @classmethod
    def now(cls, tz=None):
        return cls(2026, 12, 20, 6, 21, 3, 387109, tzinfo=tz)


def mock_make_request(method: str, url: str, *args, **kwargs):
    if method == "head":
        file_name = url.split("/")[-1]
        return MockResponse(
            headers={
                "Last-Modified": LAST_MODIFIED.get(
                    file_name, "Fri, 26 Jun 2026 21:07:20 GMT"
                )
            }
        )
    raise ValueError(f"Unexpected method: {method}")


@pytest.fixture(autouse=True)
def mock_requests(monkeypatch):
    monkeypatch.setattr(data_check, "make_request", mock_make_request)
    monkeypatch.setattr(data_check, "datetime", FixedDatetime)
    monkeypatch.setattr(data_check, "START_YEAR", 2025)


def test_find_files_newer_than():
    last_processed_date = parse_date(LAST_MODIFIED["yellow_tripdata_2026-07.parquet"])
    urls = data_check.get_months_to_process(URL_TEMPLATE, last_processed_date)
    file_names = {url.split("/")[-1] for url, _ in urls}
    assert file_names == {
        "yellow_tripdata_2026-08.parquet",
        "yellow_tripdata_2026-09.parquet",
        "yellow_tripdata_2026-10.parquet",
    }


def test_no_new_files():
    last_processed_date = parse_date(LAST_MODIFIED["yellow_tripdata_2026-10.parquet"])
    urls = data_check.get_months_to_process(URL_TEMPLATE, last_processed_date)
    # 'not urls' fails if the function is changed and returns None (for example)
    assert urls == []


@pytest.mark.parametrize("last_modified", ["", "not a date"])
def test_bad_last_modified(monkeypatch, last_modified):
    def mock_bad_make_request(method: str, url: str, *args, **kwargs):
        if method == "head" and url.split("/")[-1] == "yellow_tripdata_2026-09.parquet":
            return MockResponse(headers={"Last-Modified": last_modified})
        return mock_make_request(method, url, *args, **kwargs)

    monkeypatch.setattr(data_check, "make_request", mock_bad_make_request)

    last_processed_date = parse_date(LAST_MODIFIED["yellow_tripdata_2026-07.parquet"])
    urls = data_check.get_months_to_process(URL_TEMPLATE, last_processed_date)
    file_names = {url.split("/")[-1] for url, _ in urls}
    assert file_names == {
        "yellow_tripdata_2026-08.parquet",
        "yellow_tripdata_2026-10.parquet",
    }


def test_skip_unpublished_and_failed_months(monkeypatch):
    def mock_error_make_request(method: str, url: str, *args, **kwargs):
        file_name = url.split("/")[-1]
        if file_name == "yellow_tripdata_2026-11.parquet":
            raise RequestException()
        if file_name == "yellow_tripdata_2026-12.parquet":
            response = Response()
            response.status_code = 404
            raise RequestException(response=response)
        return mock_make_request(method, url, *args, **kwargs)

    monkeypatch.setattr(data_check, "make_request", mock_error_make_request)

    last_processed_date = parse_date(LAST_MODIFIED["yellow_tripdata_2026-07.parquet"])
    urls = data_check.get_months_to_process(URL_TEMPLATE, last_processed_date)
    file_names = {url.split("/")[-1] for url, _ in urls}
    assert file_names == {
        "yellow_tripdata_2026-08.parquet",
        "yellow_tripdata_2026-09.parquet",
        "yellow_tripdata_2026-10.parquet",
    }
