from utils.utils import get_with_retry
from utils.utils import source_color
from utils.utils import normalize_host, is_valid_subdomain

def get_subdomains(domain, retries, timeout, verbose=False):
    url = "https://api.certspotter.com/v1/issuances"
    parameters = {
        "domain": domain,
        "include_subdomains": "true",
        "expand": "dns_names"
    }
    header_value = {"User-Agent": "SubEnum/1.0"}
    subdomains = set()

    while True:
        response = get_with_retry(url, params=parameters, headers=header_value, retries=retries,
                                  timeout=timeout, verbose=verbose, source_name="certspotter")

        if response is None:
            break

        try:
            data = response.json()

        except ValueError:
            if verbose:
                print(f"[-] [{source_color('certspotter')}]: Invalid JSON format, skipping...\n")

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
