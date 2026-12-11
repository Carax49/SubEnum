from utils.network import get_with_retry, USER_AGENT
from utils.output import source_color
from utils.domain import normalize_host, is_valid_subdomain

NAME = "anubisdb"
NEEDS_KEY = False

def get_subdomains(domain, retries, timeout, verbose=False):
    url = f"https://anubisdb.com/anubis/subdomains/{domain}"
    header_value = {"User-Agent": USER_AGENT}

    response = get_with_retry(url, headers=header_value, retries=retries, timeout=timeout,
                              verbose=verbose, source_name=NAME)

    if response is None:
        return set()

    try:
        data = response.json()

    except ValueError:
        if verbose:
            print(f"[-] [{source_color(NAME)}]: Invalid JSON format, skipping...\n")

        return set()

    subdomains = set()

    for name in data if isinstance(data, list) else []:
        host = normalize_host(name)

        if is_valid_subdomain(host, domain):
            subdomains.add(host)

    return subdomains
