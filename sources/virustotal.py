from utils.network import get_with_retry
from utils.config import load_api_key
from utils.output import source_color
from utils.domain import normalize_host, is_valid_subdomain

NAME = "virustotal"
NEEDS_KEY = True

def get_subdomains(domain, retries, timeout, verbose=False):
    VIRUSTOTAL_KEY = load_api_key("VIRUSTOTAL")
    if not VIRUSTOTAL_KEY:
        if verbose:
            print(f"[-] [{source_color(NAME)}]: Missing API key, skipping...\n")

        return set()
    
    url = f"https://www.virustotal.com/api/v3/domains/{domain}/subdomains"
    header_value = {"x-apikey": VIRUSTOTAL_KEY}
    subdomains = set()

    while url:
        response = get_with_retry(url, headers=header_value, retries=retries, timeout=timeout, 
                                  verbose=verbose, source_name=NAME)

        if response is None:
            break

        try:
            data = response.json()

        except ValueError:
            if verbose:
                print(f"[-] [{source_color(NAME)}]: Invalid JSON format, skipping...\n")
            return set()

        for item in data.get("data") or []:
            host = normalize_host(item.get("id"))

            if is_valid_subdomain(host, domain):
                subdomains.add(host)

        url = (data.get("links") or {}).get("next")

    return subdomains