from utils.utils import get_with_retry
from utils.utils import source_color
from utils.utils import normalize_host, is_valid_subdomain

def get_subdomains(domain, retries, timeout, verbose=False):
    url = f"https://anubisdb.com/anubis/subdomains/{domain}"
    header_value = {"User-Agent": "SubEnum/1.0"}

    response = get_with_retry(url, headers=header_value, retries=retries, timeout=timeout,
                              verbose=verbose, source_name="anubisdb")

    if response is None:
        return set()

    try:
        data = response.json()

    except ValueError:
        if verbose:
            print(f"[-] [{source_color('anubisdb')}]: Invalid JSON format, skipping...\n")

        return None

    subdomains = set()

    for name in data if isinstance(data, list) else []:
        host = normalize_host(name)

        if is_valid_subdomain(host, domain):
            subdomains.add(host)

    return subdomains
