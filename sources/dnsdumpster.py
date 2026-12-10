from utils.utils import get_with_retry
from utils.utils import load_api_key
from utils.utils import source_color
from utils.utils import normalize_host, is_valid_subdomain

def get_subdomains(domain, retries, timeout, verbose=False):
    DNSDUMPSTER_KEY = load_api_key("DNSDUMPSTER")

    if not DNSDUMPSTER_KEY:
        if verbose:
            print(f"[-] [{source_color('dnsdumpster')}]: Missing API key, skipping...\n")

        return None

    subdomains = set()
        
    url = f"https://api.dnsdumpster.com/domain/{domain}"
    header = {"X-API-Key": DNSDUMPSTER_KEY}

    response = get_with_retry(url, headers=header, retries=retries, timeout=timeout, 
                              verbose=verbose, source_name="dnsdumpster")

    if response is None:
        return set()

    try:
        data = response.json()

    except ValueError:
        if verbose:
            print(f"[-] [{source_color('dnsdumpster')}]: Invalid JSON format, skipping...\n")
        return None

    for record_type in ("a", "cname", "ns"):
        for record in data.get(record_type) or []:
            host = normalize_host(record.get("host"))

            if is_valid_subdomain(host, domain):
                subdomains.add(host)

    return subdomains