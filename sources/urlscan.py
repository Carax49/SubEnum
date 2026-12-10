from utils.utils import get_with_retry
from utils.utils import source_color
from utils.utils import normalize_host, is_valid_subdomain

def get_subdomains(domain, retries, timeout, verbose=False):
    url = "https://urlscan.io/api/v1/search/"
    parameters = {
        "q": f"domain:{domain}",
        "size": 100
    }
    header_value = {"User-Agent": "SubEnum/1.0"}

    response = get_with_retry(url, params=parameters, headers=header_value, retries=retries,
                              timeout=timeout, verbose=verbose, source_name="urlscan")

    if response is None:
        return set()

    try:
        data = response.json()

    except ValueError:
        if verbose:
            print(f"[-] [{source_color('urlscan')}]: Invalid JSON format, skipping...\n")

        return None

    subdomains = set()

    for result in data.get("results") or []:
        for section in ("page", "task"):
            host = normalize_host((result.get(section) or {}).get("domain"))

            if is_valid_subdomain(host, domain):
                subdomains.add(host)

    return subdomains
