from utils.network import get_with_retry
from utils.config import load_api_key
from utils.output import source_color
from utils.domain import normalize_host, is_valid_subdomain

NAME = "alienvaultotx"
NEEDS_KEY = True

def get_subdomains(domain, retries, timeout, verbose=False):
    url = f"https://otx.alienvault.com/api/v1/indicators/domain/{domain}/passive_dns"

    ALIENVAULTOTX_KEY = load_api_key("ALIENVAULTOTX")

    if not ALIENVAULTOTX_KEY:
        if verbose:
            print(f"[-] [{source_color(NAME)}]: Missing API key, skipping...\n")

        return set()
    
    header = {"X-OTX-API-KEY": ALIENVAULTOTX_KEY}

    response = get_with_retry(url, headers=header, retries=retries, timeout=timeout, 
                              verbose=verbose, source_name=NAME)

    if response is None:
        return set()

    subdomains = set()
    try:
        data = response.json()

        for record in data.get("passive_dns") or []:
            host = normalize_host(record.get("hostname"))
            if is_valid_subdomain(host, domain):
                subdomains.add(host)
                
    except ValueError:
        if verbose:
            print(f"[-] [{source_color(NAME)}]: Invalid JSON format, skipping...\n")

        return set()

    return subdomains