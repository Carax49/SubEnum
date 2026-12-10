from utils.utils import get_with_retry
from utils.utils import load_api_key
from utils.utils import source_color
from utils.utils import normalize_host, is_valid_subdomain

def get_subdomains(domain, retries, timeout, verbose=False):
    VIRUSTOTAL_KEY = load_api_key("VIRUSTOTAL")
    if not VIRUSTOTAL_KEY:
        if verbose:
            print(f"[-] [{source_color('virustotal')}]: Missing API key, skipping...\n")

        return None
    
    url = f"https://www.virustotal.com/api/v3/domains/{domain}/subdomains"
    header_value = {"x-apikey": VIRUSTOTAL_KEY}
    subdomains = set()

    while url:
        response = get_with_retry(url, headers=header_value, retries=retries, timeout=timeout, 
                                  verbose=verbose, source_name="virustotal")

        if response is None:
            break

        try:
            data = response.json()

        except ValueError:
            if verbose:
                print(f"[-] [{source_color('virustotal')}]: Invalid JSON format, skipping...\n")
            return None

        for item in data.get("data") or []:
            host = normalize_host(item.get("id"))

            if is_valid_subdomain(host, domain):
                subdomains.add(host)

        url = (data.get("links") or {}).get("next")

    return subdomains