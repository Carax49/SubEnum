import re

from utils.network import get_with_retry, USER_AGENT
from utils.domain import normalize_host, is_valid_subdomain

NAME = "rapiddns"
NEEDS_KEY = False

TD_PATTERN = re.compile(r"<td>([^<]+)</td>")

def get_subdomains(domain, retries, timeout, verbose=False):
    url = f"https://rapiddns.io/subdomain/{domain}"
    parameters = {"full": 1}
    header_value = {"User-Agent": USER_AGENT}

    response = get_with_retry(url, params=parameters, headers=header_value, retries=retries,
                              timeout=timeout, verbose=verbose, source_name=NAME)

    if response is None:
        return set()

    subdomains = set()

    for cell in TD_PATTERN.findall(response.text):
        host = normalize_host(cell)

        if is_valid_subdomain(host, domain):
            subdomains.add(host)

    return subdomains
