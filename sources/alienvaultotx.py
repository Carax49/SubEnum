# sources/alienvault.py
from utils.utils import get_with_retry
from config.api_key import ALIENVAULTOTX_KEY

def get_subdomains(domain, retries, timeout, verbose=False):
    url = f"https://otx.alienvault.com/api/v1/indicators/domain/{domain}/passive_dns"

    if ALIENVAULTOTX_KEY == "":
        if verbose:
            print("[-] [ALIENVAULT]: Missing API key, skipping\n")

        return None

    response = get_with_retry(url, headers=header, retries=retries, timeout=timeout, 
                              verbose=verbose, source_name="ALIENVAULTOTX")
    header = {"X-OTX-API-KEY": ALIENVAULTOTX_KEY}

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
        pass

    return subdomains