import os
import sys
import random
from concurrent.futures import ThreadPoolExecutor
from utils.config import TOOL_NAME
from utils.output import tool_name_color

import dns.exception
import dns.name
import dns.resolver

DNS_THREADS = 50
DNS_SERVERS = ["1.1.1.1", "1.0.0.1", "8.8.8.8", "8.8.4.4", "9.9.9.9"]

DNS_TIMEOUT = 3     # seconds per query
DNS_TRIES = 2       # try another server on timeout


def query(host, record_type, server):
    resolver = dns.resolver.Resolver(configure=False)   # ignore OS settings
    resolver.nameservers = [server]
    resolver.lifetime = DNS_TIMEOUT

    answer = resolver.resolve(host, record_type, search=False)
    return {rdata.to_text() for rdata in answer}

def resolve_host(host):
    
    for _ in range(DNS_TRIES):
        server = random.choice(DNS_SERVERS)
        ips = set()

        try:
            for record_type in ("A", "AAAA"):
                try:
                    ips |= query(host, record_type, server)

                except dns.resolver.NoAnswer:
                    continue

            return ips

        except (dns.resolver.NXDOMAIN, dns.resolver.YXDOMAIN, dns.name.EmptyLabel,
                dns.name.LabelTooLong, dns.name.NameTooLong):
            return set()

        except (dns.exception.Timeout, dns.resolver.NoNameservers):
            continue

        except dns.exception.DNSException:
            return set()

    return set()

def resolve_subdomains(subdomains, threads=DNS_THREADS, verbose=False, silent=False):

    subdomains = list(subdomains)
    resolved = {}

    if not silent:
        print(f"[*] [{tool_name_color(TOOL_NAME)}] Resolving {len(subdomains)} subdomain(s) with {threads} threads "
              f"via {', '.join(DNS_SERVERS)}...\n")

    executor = ThreadPoolExecutor(max_workers=threads)

    try:
        for host, ips in zip(subdomains, executor.map(resolve_host, subdomains)):
            if ips:
                resolved[host] = sorted(ips)

    except KeyboardInterrupt:
        print(f"[!] [{tool_name_color(TOOL_NAME)}] Exit by user.")
        sys.stdout.flush()

        executor.shutdown(wait=False, cancel_futures=True)
        os._exit(130)

    executor.shutdown()

    if not silent:
        print(f"[*] [{tool_name_color(TOOL_NAME)}] {len(resolved)} resolved, {len(subdomains) - len(resolved)} dropped\n")

    return resolved
