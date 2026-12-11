def normalize_host(host):
    if not host:
        return None

    host = host.strip().lower().rstrip(".")
    if host.startswith("*."):
        host = host[2:]

    return host or None

def is_valid_subdomain(host, domain):
    if not host or "@" in host or " " in host:
        return False

    domain = domain.lower().rstrip(".")
    return host == domain or host.endswith("." + domain)
