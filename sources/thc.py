import csv

from utils.utils import get_with_retry
from utils.utils import source_color
from utils.utils import normalize_host, is_valid_subdomain

def get_subdomains(domain, retries, timeout, verbose=False):
    url = "https://ip.thc.org/api/v1/subdomains/download"
    parameters = {
        "domain": domain,
        "limit": 100000
    }
    header_value = {"User-Agent": "SubEnum/1.0"}

    response = get_with_retry(url, params=parameters, headers=header_value, retries=retries,
                              timeout=timeout, verbose=verbose, source_name="thc")

    if response is None:
        return set()

    reader = csv.DictReader(response.text.splitlines())

    if "subdomain" not in (reader.fieldnames or []):
        if verbose:
            print(f"[-] [{source_color('thc')}]: Unexpected response format, skipping...\n")

        return None

    subdomains = set()

    for row in reader:
        host = normalize_host(row.get("subdomain"))

        if is_valid_subdomain(host, domain):
            subdomains.add(host)

    return subdomains
