import logging
from datetime import datetime

from dateutil.parser import parse
from requests import RequestException

from .utils import make_request

logger = logging.getLogger(__name__)

START_YEAR = 2025


def get_months_to_process(
    url_template: str, last_checked: datetime
) -> list[tuple[str, datetime]]:
    """Retrieve the URLs for files updated after the last checked date."""

    logger.info(f'Checking for data newer than "{last_checked}"')

    today = datetime.now()
    end_year = today.year
    end_month = today.month

    months = range(1, 13)

    urls = []
    for year in range(START_YEAR, end_year + 1):
        for month in months:
            if year == end_year and month > end_month:
                # Break before reaching future months
                break

            url = url_template.format(year=year, month=f"{month:02d}")
            try:
                r = make_request("head", url, timeout=30)
            except RequestException as e:
                # Skip unpublished file for month and year
                if e.response is not None and e.response.status_code in (403, 404):
                    continue
                logger.warning(f"Failed to request HEAD for {year=}, {month=}:\n {e}")
                continue

            if not (last_modified := r.headers.get("Last-Modified")):
                logger.warning(f"Skipping file for {year=}, {month=}")
                continue

            try:
                last_modified = parse(last_modified)
            except Exception as e:  # noqa: BLE001
                logger.warning(f'Skipping bad date "{last_modified}":\n {e}')
                continue

            if last_modified > last_checked:
                urls.append((url, last_modified))
    return urls
