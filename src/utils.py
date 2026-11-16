import logging

import requests

logger = logging.getLogger(__name__)


def make_request(method: str, url: str, *args, **kwargs) -> requests.Response:
    function = getattr(requests, method)
    logger.debug(f"Request method {method.upper()} url {url}")
    r = function(url, *args, **kwargs)
    r.raise_for_status()
    return r
