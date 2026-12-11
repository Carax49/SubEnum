from utils.network import get_with_retry, USER_AGENT
from utils.output import source_color
from utils.domain import normalize_host, is_valid_subdomain

NAME = "urlscan"
NEEDS_KEY = False

def get_subdomains(domain, retries, timeout, verbose=False):
    url = "https://urlscan.io/api/v1/search/"
    parameters = {
        "q": f"domain:{domain}",
        "size": 100
    }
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

    subdomains = set()

    for result in data.get("results") or []:
        for section in ("page", "task"):
            host = normalize_host((result.get(section) or {}).get("domain"))

            if is_valid_subdomain(host, domain):
                subdomains.add(host)

    return subdomains
