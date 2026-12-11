from utils.network import get_with_retry, USER_AGENT
from utils.output import source_color
from utils.domain import normalize_host, is_valid_subdomain

NAME = "waybackmachine"
NEEDS_KEY = False

def get_subdomains(domain, retries, timeout, verbose=False):
    url = "https://web.archive.org/cdx/search/cdx"
    parameters = {
        "url": f"*.{domain}",
        "output": "json",
        "fl": "original",
        "collapse": "urlkey"
    }
    header_value = {
        "User-Agent": USER_AGENT
    }

    response = get_with_retry(url, params=parameters, headers=header_value, retries=retries, 
                              timeout=timeout, verbose=verbose, source_name=NAME)

    if response is None:
        return set()

    subdomains = set()

    try:
        data = response.json()

    except ValueError:
        if verbose:
            print(f"[-] [{source_color(NAME)}]: Invalid JSON format, skipping...\n")

        return set()

    for row in data[1:]:
        if not row:
            continue

        url_found = row[0]
        host = normalize_host(url_found.split("//")[-1].split("/")[0].split(":")[0])

        if is_valid_subdomain(host, domain):
            subdomains.add(host)

    return subdomains