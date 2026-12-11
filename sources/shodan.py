from utils.network import get_with_retry, USER_AGENT
from utils.config import load_api_key
from utils.output import source_color
from utils.domain import normalize_host, is_valid_subdomain

NAME = "shodan"
NEEDS_KEY = True

def get_subdomains(domain, retries, timeout, verbose=False):
    SHODAN_KEY = load_api_key("SHODAN")
    if not SHODAN_KEY:
        if verbose:
            print(f"[-] [{source_color(NAME)}]: Missing API key, skipping...\n")

        return set()

    url = f"https://api.shodan.io/dns/domain/{domain}"
    header_value = {"User-Agent": USER_AGENT}
    subdomains = set()
    page = 1

    while True:
        parameters = {"key": SHODAN_KEY, "page": page}

        response = get_with_retry(url, params=parameters, headers=header_value, retries=retries,
                                  timeout=timeout, verbose=verbose, source_name=NAME)

        if response is None:
            break

        try:
            data = response.json()

        except ValueError:
            if verbose:
                print(f"[-] [{source_color(NAME)}]: Invalid JSON format, skipping...\n")

            break

        if data.get("error"):
            if verbose:
                print(f"[-] [{source_color(NAME)}]: {data.get('error')}, skipping...\n")

            break

        # "subdomains" only holds the labels (www, api, ...), so append the domain
        for label in data.get("subdomains") or []:
            if not label or label == "*":
                continue

            host = normalize_host(f"{label}.{domain}")

            if is_valid_subdomain(host, domain):
                subdomains.add(host)

        if not data.get("more"):
            break

        page += 1

    return subdomains
