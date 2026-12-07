from utils.utils import get_with_retry

def get_subdomains(domain, retries, timeout, verbose=False):
    if timeout < 60:
        timeout = 60
        
    url = f"https://crt.sh/?q=%25.{domain}&output=json"
    response = get_with_retry(url, retries=retries, timeout=timeout, verbose=verbose, source_name="CRT.SH")

    if response is None:
        return set()

    data = response.json()
    subdomains = set()

    for cert in data:
        for name in cert["name_value"].split("\n"):
            name = name.strip()

            if name.startswith("*."):
                name = name[2:]
                
            subdomains.add(name)

    return subdomains