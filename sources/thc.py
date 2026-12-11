import csv

from utils.network import get_with_retry, USER_AGENT
from utils.output import source_color
from utils.domain import normalize_host, is_valid_subdomain

NAME = "thc"
NEEDS_KEY = False

def get_subdomains(domain, retries, timeout, verbose=False):
    url = "https://ip.thc.org/api/v1/subdomains/download"
    parameters = {
        "domain": domain,
        "limit": 100000
    }
    header_value = {"User-Agent": USER_AGENT}

    response = get_with_retry(url, params=parameters, headers=header_value, retries=retries,
                              timeout=timeout, verbose=verbose, source_name=NAME)

    if response is None:
        return set()

    reader = csv.DictReader(response.text.splitlines())

    if "subdomain" not in (reader.fieldnames or []):
        if verbose:
            print(f"[-] [{source_color(NAME)}]: Unexpected response format, skipping...\n")

        return set()

    subdomains = set()

    for row in reader:
        host = normalize_host(row.get("subdomain"))

        if is_valid_subdomain(host, domain):
            subdomains.add(host)

    return subdomains
