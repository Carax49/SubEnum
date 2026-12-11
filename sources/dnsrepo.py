import re

from utils.network import get_with_retry, USER_AGENT
from utils.domain import normalize_host, is_valid_subdomain

NAME = "dnsrepo"
NEEDS_KEY = False

def get_subdomains(domain, retries, timeout, verbose=False):
    # Server is slow (often 20-40s per request)
    if timeout < 60:
        timeout = 60

    # Without an account only the first 150 records are shown
    url = "https://dnsrepo.noc.org/"
    parameters = {"domain": domain}
    header_value = {"User-Agent": USER_AGENT}

    response = get_with_retry(url, params=parameters, headers=header_value, retries=retries,
                              timeout=timeout, verbose=verbose, source_name=NAME)

    if response is None:
        return set()

    # Hosts appear in links and table cells, often with a trailing dot (www.example.com.)
    host_pattern = re.compile(r"[a-zA-Z0-9._-]+\." + re.escape(domain) + r"\.?")

    subdomains = set()

    for name in host_pattern.findall(response.text):
        host = normalize_host(name)

        if is_valid_subdomain(host, domain):
            subdomains.add(host)

    return subdomains
