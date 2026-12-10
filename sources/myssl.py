from utils.utils import get_with_retry
from utils.utils import source_color
from utils.utils import normalize_host, is_valid_subdomain

def get_subdomains(domain, retries, timeout, verbose=False):
    url = "https://myssl.com/api/v1/discover_sub_domain"
    parameters = {"domain": domain}
    header_value = {"User-Agent": "SubEnum/1.0"}

    response = get_with_retry(url, params=parameters, headers=header_value, retries=retries,
                              timeout=timeout, verbose=verbose, source_name="myssl")

    if response is None:
        return set()

    try:
        data = response.json()

    except ValueError:
        if verbose:
            print(f"[-] [{source_color('myssl')}]: Invalid JSON format, skipping...\n")

        return None

    # code != 0 means the API returned an error
    if data.get("code") != 0:
        if verbose:
            print(f"[-] [{source_color('myssl')}]: {data.get('error') or 'API error'}, skipping...\n")

        return set()

    subdomains = set()

    for record in data.get("data") or []:
        host = normalize_host(record.get("domain"))

        if is_valid_subdomain(host, domain):
            subdomains.add(host)

    return subdomains
