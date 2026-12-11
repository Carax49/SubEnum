from utils.network import request_with_retry, USER_AGENT
from utils.config import load_api_key, load_config_value
from utils.output import source_color
from utils.domain import normalize_host, is_valid_subdomain

NAME = "censys"
NEEDS_KEY = True

# Censys Platform API (the old search.censys.io v2 API has been retired)
URL = "https://api.platform.censys.io/v3/global/search/query"
PAGE_SIZE = 100

def get_subdomains(domain, retries, timeout, verbose=False):
    # Personal Access Token, created in the Censys Platform account settings
    CENSYS_KEY = load_api_key("CENSYS")
    if not CENSYS_KEY:
        if verbose:
            print(f"[-] [{source_color(NAME)}]: Missing API key, skipping...\n")

        return None

    header_value = {
        "User-Agent": USER_AGENT,
        "Authorization": f"Bearer {CENSYS_KEY}",
        "Content-Type": "application/json"
    }

    # Organization ID is optional, needed when the token belongs to an organization
    CENSYS_ORG_ID = load_config_value("CENSYS_ORG_ID")
    if CENSYS_ORG_ID:
        header_value["X-Organization-ID"] = CENSYS_ORG_ID

    body = {
        "query": f"cert.names: {domain}",
        "fields": ["cert.names"],
        "page_size": PAGE_SIZE
    }
    subdomains = set()

    while True:
        response = request_with_retry(URL, method="POST", headers=header_value, json=body, retries=retries,
                                      timeout=timeout, verbose=verbose, source_name=NAME)

        if response is None:
            break

        try:
            data = response.json()

        except ValueError:
            if verbose:
                print(f"[-] [{source_color(NAME)}]: Invalid JSON format, skipping...\n")

            break

        result = data.get("result") or {}

        # Certificates can also list other domains, so filter them
        for hit in result.get("hits") or []:
            certificate = (hit.get("certificate_v1") or {}).get("resource") or {}

            for name in certificate.get("names") or []:
                host = normalize_host(name)

                if is_valid_subdomain(host, domain):
                    subdomains.add(host)

        cursor = result.get("next_page_token")
        if not cursor:
            break

        body["cursor"] = cursor

    return subdomains
