from utils.network import get_with_retry, USER_AGENT
from utils.output import source_color
from utils.domain import normalize_host, is_valid_subdomain

NAME = "certspotter"
NEEDS_KEY = False

def get_subdomains(domain, retries, timeout, verbose=False):
    url = "https://api.certspotter.com/v1/issuances"
    parameters = {
        "domain": domain,
        "include_subdomains": "true",
        "expand": "dns_names"
    }
    header_value = {"User-Agent": USER_AGENT}
    subdomains = set()

    while True:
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

        if not data:
            break

        for cert in data:
            for name in cert.get("dns_names") or []:
                host = normalize_host(name)

                if is_valid_subdomain(host, domain):
                    subdomains.add(host)

        last_id = data[-1].get("id")

        # Stop if the cursor does not move, avoids an endless loop
        if not last_id or last_id == parameters.get("after"):
            break

        parameters["after"] = last_id

    return subdomains
