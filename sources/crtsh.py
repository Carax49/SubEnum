from utils.network import get_with_retry
from utils.output import source_color
from utils.domain import normalize_host, is_valid_subdomain

NAME = "crtsh"
NEEDS_KEY = False

def get_subdomains(domain, retries, timeout, verbose=False):
    if timeout < 60:
        timeout = 60

    subdomains = set()
        
    url = f"https://crt.sh/?q=%25.{domain}&output=json"
    response = get_with_retry(url, retries=retries, timeout=timeout, verbose=verbose, source_name=NAME)

    if response is None:
        return set()

    try:
        data = response.json()
        
    except ValueError:
        if verbose:
            print(f"[-] [{source_color(NAME)}]: Invalid JSON format, skipping\n")
        return set()

    for cert in data:
        for name in (cert.get("name_value") or "").split("\n"):
            host = normalize_host(name)

            if is_valid_subdomain(host, domain):
                subdomains.add(host)

    return subdomains