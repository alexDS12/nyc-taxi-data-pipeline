import os

import pytest
from requests import ConnectionError, Response

from src import downloader

URL = "https://fakeurl/trip-data/yellow_tripdata_2026-10.parquet"


class FakeResponse(Response):
    def __init__(
        self, chunks: list[bytes], fail_after_chunk: int | None = None
    ) -> None:
        super().__init__()
        self._chunks = chunks
        self._fail_after_chunk = fail_after_chunk
        self.status_code = 200

    def iter_content(self, chunk_size: int | None = 1, decode_unicode: bool = False):
        for i, chunk in enumerate(self._chunks):
            if not chunk:
                break
            if self._fail_after_chunk is not None and self._fail_after_chunk == i:
                raise ConnectionError()
            yield chunk

    def close(self):
        pass


def mock_make_request(method: str, url: str, *args, **kwargs):
    return FakeResponse(
        [b"row1", b"row2", b"row3", b"row4"],
        fail_after_chunk=mock_make_request.fail_after_chunk,
    )


@pytest.fixture(autouse=True)
def mock_requests(monkeypatch):
    monkeypatch.setattr(downloader, "make_request", mock_make_request)


# Initialize the attribute to avoid exception
mock_make_request.fail_after_chunk = None


def test_writes_and_removes_tmp_file(tmp_path):
    file_path = downloader.download_parquet(URL, str(tmp_path))

    assert file_path == f"{tmp_path}/yellow_tripdata_2026-10.parquet"
    with open(f"{tmp_path}/yellow_tripdata_2026-10.parquet", "rb") as file:
        assert file.read() == b"row1row2row3row4"


def test_failed_download_no_file(monkeypatch, tmp_path):
    monkeypatch.setattr(mock_make_request, "fail_after_chunk", 1)

    with pytest.raises(RuntimeError, match="^Failed to download"):
        downloader.download_parquet(URL, str(tmp_path))

    assert os.listdir(tmp_path) == []
