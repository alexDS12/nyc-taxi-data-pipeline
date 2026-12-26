import logging
from datetime import UTC, datetime

import requests

logger = logging.getLogger(__name__)


def make_request(method: str, url: str, *args, **kwargs) -> requests.Response:
    function = getattr(requests, method)
    logger.debug(f"Request method {method.upper()} url {url}")
    r = function(url, *args, **kwargs)
    r.raise_for_status()
    return r


def parse_date(dt_str: str, dt_format: str = "%a, %d %b %Y %H:%M:%S %Z") -> datetime:
    return datetime.strptime(dt_str, dt_format).replace(tzinfo=UTC)
