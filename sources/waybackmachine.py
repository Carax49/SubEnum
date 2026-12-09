from utils.utils import get_with_retry
from utils.utils import source_color

def get_subdomains(domain, retries, timeout, verbose=False):
    url = "https://web.archive.org/cdx/search/cdx"
    parameters = {
        "url": f"*.{domain}",
        "output": "json",
        "fl": "original",
        "collapse": "urlkey"
    }
    header_value = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
    }

    response = get_with_retry(url, params=parameters, headers=header_value, retries=retries, 
                              timeout=timeout, verbose=verbose, source_name="waybackmachine")

    if response is None:
        return set()

    subdomains = set()

    try:
        data = response.json()

    except ValueError:
        if verbose:
            print(f"[-] [{source_color('waybackmachine')}]: Invalid JSON format, skipping...\n")

        return None

    
    for row in data[1:]:
        url_found = row[0]
        
        host = url_found.split("//")[-1].split("/")[0].split(":")[0].lower()

        if host.startswith("*."):
            host = host[2:]

        if host.endswith(domain):
            subdomains.add(host)

    return subdomains