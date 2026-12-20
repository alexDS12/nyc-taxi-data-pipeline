import logging
import os

from .utils import make_request

logger = logging.getLogger(__name__)


def download_parquet(url: str, output_dir: str) -> str:
    """Download monthly taxi dataset."""

    file_path = f"{output_dir}/{url.split('/')[-1]}"
    # Write to temporary file first to prevent failed partial writes
    tmp_path = f"{file_path}.part"

    logger.info(f'Downloading "{url}"')

    try:
        r = make_request("get", url, stream=True, timeout=60)

        with r, open(tmp_path, "wb") as tmp_file:
            for chunk in r.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    tmp_file.write(chunk)

        os.replace(tmp_path, file_path)
    except Exception as e:  # noqa: BLE001
        try:
            os.unlink(tmp_path)
            logger.debug(f"Deleted tmp file {tmp_path}")
        except FileNotFoundError:
            pass
        raise RuntimeError(f'Failed to download "{url}":\n {e}')

    return file_path
