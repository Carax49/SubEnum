from utils.network import get_with_retry
from utils.config import load_api_key
from utils.output import source_color
from utils.domain import normalize_host, is_valid_subdomain

NAME = "hackertarget"
NEEDS_KEY = False

def get_subdomains(domain, retries, timeout, verbose=False):
    url = "https://api.hackertarget.com/hostsearch/"
    parameters = {"q": domain}

    HACKERTARGET_KEY = load_api_key("HACKERTARGET")
    if HACKERTARGET_KEY:
        parameters["apikey"] = HACKERTARGET_KEY

    response = get_with_retry(url, params=parameters, retries=retries, timeout=timeout,
                              verbose=verbose, source_name=NAME)

    if response is None:
        return set()

    text = response.text.strip()

    if not text or "," not in text:
        if verbose:
            print(f"[-] [{source_color(NAME)}]: {text or 'Empty response'}, skipping...\n")

        return set()

    subdomains = set()

    for line in text.splitlines():
        host = normalize_host(line.split(",")[0])

        if is_valid_subdomain(host, domain):
            subdomains.add(host)

    return subdomains
