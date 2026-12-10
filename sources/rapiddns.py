import re

from utils.utils import get_with_retry
from utils.utils import normalize_host, is_valid_subdomain

TD_PATTERN = re.compile(r"<td>([^<]+)</td>")

def get_subdomains(domain, retries, timeout, verbose=False):
    # Without login only the first 100 rows are shown (page parameter is ignored)
    url = f"https://rapiddns.io/subdomain/{domain}"
    parameters = {"full": 1}
    header_value = {"User-Agent": "SubEnum/1.0"}

    response = get_with_retry(url, params=parameters, headers=header_value, retries=retries,
                              timeout=timeout, verbose=verbose, source_name="rapiddns")

    if response is None:
        return set()

    subdomains = set()

    for cell in TD_PATTERN.findall(response.text):
        host = normalize_host(cell)

        if is_valid_subdomain(host, domain):
            subdomains.add(host)

    return subdomains
