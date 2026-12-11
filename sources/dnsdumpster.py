from utils.network import get_with_retry
from utils.config import load_api_key
from utils.output import source_color
from utils.domain import normalize_host, is_valid_subdomain

NAME = "dnsdumpster"
NEEDS_KEY = True

def get_subdomains(domain, retries, timeout, verbose=False):
    DNSDUMPSTER_KEY = load_api_key("DNSDUMPSTER")

    if not DNSDUMPSTER_KEY:
        if verbose:
            print(f"[-] [{source_color(NAME)}]: Missing API key, skipping...\n")

        return set()

    subdomains = set()
        
    url = f"https://api.dnsdumpster.com/domain/{domain}"
    header = {"X-API-Key": DNSDUMPSTER_KEY}

    response = get_with_retry(url, headers=header, retries=retries, timeout=timeout, 
                              verbose=verbose, source_name=NAME)

    if response is None:
        return set()

    try:
        data = response.json()

    except ValueError:
        if verbose:
            print(f"[-] [{source_color(NAME)}]: Invalid JSON format, skipping...\n")
        return set()

    for record_type in ("a", "cname", "ns"):
        for record in data.get(record_type) or []:
            host = normalize_host(record.get("host"))

            if is_valid_subdomain(host, domain):
                subdomains.add(host)

    return subdomains