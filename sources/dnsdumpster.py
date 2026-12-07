from utils.utils import get_with_retry
from config.api_key import DNSDUMPSTER_KEY

def get_subdomains(domain, retries, timeout, verbose=False):
    if not DNSDUMPSTER_KEY:
        if verbose:
            print("[-] [dnsdumpster]: Missing API key, skipping\n")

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
            print("[-] [dnsdumpster]: Invalid JSON format, skipping\n")
        return None

    for record_type in ("a", "cname", "ns"):

        if data.get(record_type):
            for x in data.get(record_type):

                if (x.get("host")):
                    sub = x.get("host")

                    if sub.endswith("." + domain):
                        subdomains.add(sub)

    return subdomains