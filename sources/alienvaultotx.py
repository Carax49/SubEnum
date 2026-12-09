# sources/alienvault.py
from utils.utils import get_with_retry
from utils.utils import load_api_key
from utils.utils import source_color

def get_subdomains(domain, retries, timeout, verbose=False):
    url = f"https://otx.alienvault.com/api/v1/indicators/domain/{domain}/passive_dns"

    ALIENVAULTOTX_KEY = load_api_key("ALIENVAULTOTX")

    if not ALIENVAULTOTX_KEY:
        if verbose:
            print(f"[-] [{source_color('alienvaultotx')}]: Missing API key, skipping...\n")

        return None
    
    header = {"X-OTX-API-KEY": ALIENVAULTOTX_KEY}

    response = get_with_retry(url, headers=header, retries=retries, timeout=timeout, 
                              verbose=verbose, source_name="alienvaultotx")

    if response is None:
        return set()

    subdomains = set()
    try:
        data = response.json()

        for record in data.get("passive_dns", []):
            hostname = record.get("hostname")
            if hostname and hostname.endswith(domain):
                subdomains.add(hostname)
                
    except ValueError:
        if verbose:
            print(f"[-] [{source_color('alienvaultotx')}]: Invalid JSON format, skipping...\n")

        return None

    return subdomains