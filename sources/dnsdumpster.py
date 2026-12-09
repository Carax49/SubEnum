from utils.utils import get_with_retry
from utils.utils import load_api_key
from utils.utils import source_color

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

        if data.get(record_type):
            for x in data.get(record_type):

                if (x.get("host")):
                    sub = x.get("host")

                    if sub.endswith("." + domain):
                        subdomains.add(sub)

    return subdomains