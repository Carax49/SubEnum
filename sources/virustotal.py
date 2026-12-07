from config.api_key import VIRUS_TOTAL_KEY
from utils.utils import get_with_retry

    
def get_subdomains(domain, retries, timeout, verbose=False):
    if (VIRUS_TOTAL_KEY == ""):
        if verbose:
            print(f"[-] [VIRUSTOTAL]: Missing API key, skipping\n")

        return None
    
    url = f"https://www.virustotal.com/api/v3/domains/{domain}/subdomains"
    header_value = {"x-apikey": VIRUS_TOTAL_KEY}
    subdomains = set()

    while url:
        response = get_with_retry(url, headers=header_value, retries=retries, timeout=timeout, verbose=verbose, source_name="VIRUSTOTAL")

        if response is None:
            break

        data = response.json()

        for item in data.get("data"):
            name = item.get("id")

            if name.startswith("*."):
                name = name[2:]
            
            subdomains.add(name)
        
        url = data.get("links").get("next")

    return subdomains

"""
data = {
    "data": [
        {
            "id": "youth.uet.vnu.edu.vn",
            "type": "domain",
            "links": {...},
            "attributes": {...},       # DNS records, cert, VT scan results...
            "context_attributes": {...}
        },
        {
            "id": "naprock-procon2026.uet.vnu.edu.vn",
            ...
        },
    ],
    "meta": {
        "count": 119,          # tổng số subdomain tìm thấy
        "cursor": "eyJsaW1pdCI6..."   # con trỏ để lấy trang kế tiếp
    },
    "links": {
        "self": "https://www.virustotal.com/api/v3/domains/uet.vnu.edu.vn/subdomains?limit=10",
        "next": "https://www.virustotal.com/api/v3/domains/uet.vnu.edu.vn/subdomains?limit=10&cursor=eyJs..."
    }
}

"""