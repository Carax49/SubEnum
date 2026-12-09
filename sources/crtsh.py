from utils.utils import get_with_retry
from utils.utils import source_color

def get_subdomains(domain, retries, timeout, verbose=False):
    if timeout < 60:
        timeout = 60

    subdomains = set()
        
    url = f"https://crt.sh/?q=%25.{domain}&output=json"
    response = get_with_retry(url, retries=retries, timeout=timeout, verbose=verbose, source_name="crtsh")

    if response is None:
        return set()

    try:
        data = response.json()
        
    except ValueError:
        if verbose:
            print(f"[-] [{source_color('crtsh')}]: Invalid JSON format, skipping\n")
        return None

    for cert in data:
        for name in cert["name_value"].split("\n"):
            name = name.strip()

            if name.startswith("*."):
                name = name[2:]
                
            subdomains.add(name)

    return subdomains