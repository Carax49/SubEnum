from utils.utils import get_with_retry
from utils.utils import load_api_key
from utils.utils import source_color
    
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

        for item in data.get("data"):
            name = item.get("id")

            if name.startswith("*."):
                name = name[2:]
            
            subdomains.add(name)
        
        url = data.get("links").get("next")

    return subdomains