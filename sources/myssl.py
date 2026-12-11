from utils.network import get_with_retry, USER_AGENT
from utils.output import source_color
from utils.domain import normalize_host, is_valid_subdomain

NAME = "myssl"
NEEDS_KEY = False

def get_subdomains(domain, retries, timeout, verbose=False):
    url = "https://myssl.com/api/v1/discover_sub_domain"
    parameters = {"domain": domain}
    header_value = {"User-Agent": USER_AGENT}

    response = get_with_retry(url, params=parameters, headers=header_value, retries=retries,
                              timeout=timeout, verbose=verbose, source_name=NAME)

    if response is None:
        return set()

    try:
        data = response.json()

    except ValueError:
        if verbose:
            print(f"[-] [{source_color(NAME)}]: Invalid JSON format, skipping...\n")

        return set()

    if data.get("code") != 0:
        if verbose:
            print(f"[-] [{source_color(NAME)}]: {data.get('error') or 'API error'}, skipping...\n")

        return set()

    subdomains = set()

    for record in data.get("data") or []:
        host = normalize_host(record.get("domain"))

        if is_valid_subdomain(host, domain):
            subdomains.add(host)

    return subdomains
