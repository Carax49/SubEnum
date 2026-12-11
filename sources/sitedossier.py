import re

from utils.network import get_with_retry, USER_AGENT
from utils.output import source_color
from utils.domain import normalize_host, is_valid_subdomain

NAME = "sitedossier"
NEEDS_KEY = False

SITE_PATTERN = re.compile(r'<a href="/site/([^"]+)">')

def get_subdomains(domain, retries, timeout, verbose=False):
    header_value = {"User-Agent": USER_AGENT}
    subdomains = set()
    start = 1

    while True:
        # Each page holds 100 entries: /parentdomain/<domain>, /parentdomain/<domain>/101, ...
        url = f"http://www.sitedossier.com/parentdomain/{domain}"
        if start > 1:
            url += f"/{start}"

        response = get_with_retry(url, headers=header_value, retries=retries, timeout=timeout,
                                  verbose=verbose, source_name=NAME)

        if response is None:
            break

        html = response.text

        # After a few requests the site redirects to a captcha page (/audit/), stop and keep what we have
        if "/audit/" in response.url or "captcha" in html.lower():
            if verbose:
                print(f"[-] [{source_color(NAME)}]: Blocked by captcha, stopping...\n")

            break

        for name in SITE_PATTERN.findall(html):
            host = normalize_host(name)

            if is_valid_subdomain(host, domain):
                subdomains.add(host)

        # Stop when there is no link to the next page
        start += 100
        if f'/parentdomain/{domain}/{start}"' not in html:
            break

    return subdomains
