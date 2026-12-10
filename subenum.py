#!/usr/bin/env python3

import argparse
import sys
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from sources import crtsh
from sources import virustotal
from sources import waybackmachine
from sources import alienvaultotx
from sources import dnsdumpster
from sources import hackertarget
from sources import scanmalware
from sources import certspotter
from sources import anubisdb
from sources import urlscan
from sources import rapiddns
from sources import thc
from sources import myssl
from sources import sitedossier
from sources import dnsrepo

from utils.utils import list_sources
from utils.utils import save_to_file
from utils.utils import RESET_COLOR, rgb_ansi, source_color
from utils.banner import BANNER


SOURCE_FUNCTION = {
    'crtsh': crtsh.get_subdomains,
    'virustotal': virustotal.get_subdomains,
    'waybackmachine': waybackmachine.get_subdomains,
    'alienvaultotx': alienvaultotx.get_subdomains,
    'dnsdumpster': dnsdumpster.get_subdomains,
    'hackertarget': hackertarget.get_subdomains,
    'scanmalware': scanmalware.get_subdomains,
    'certspotter': certspotter.get_subdomains,
    'anubisdb': anubisdb.get_subdomains,
    'urlscan': urlscan.get_subdomains,
    'rapiddns': rapiddns.get_subdomains,
    'thc': thc.get_subdomains,
    'myssl': myssl.get_subdomains,
    'sitedossier': sitedossier.get_subdomains,
    'dnsrepo': dnsrepo.get_subdomains
}

ALL_SOURCES = list(SOURCE_FUNCTION.keys())
API_KEY_SOURCES = {'virustotal', 'alienvaultotx', 'dnsdumpster'}

def get_arguments():
    parser = argparse.ArgumentParser()

    parser.add_argument("-d", dest="domain", 
                        metavar="<domain>", 
                        help="Target domain", 
                        default=None)
    
    parser.add_argument("-o", dest="output_file", 
                        metavar="<output file>", 
                        help="Output file")
    
    parser.add_argument("-v", dest="verbose", 
                        action="store_true", 
                        help="Show verbose output")

    parser.add_argument("-t", dest="thread", type=int, 
                        metavar="<threads>", default=10, 
                        help="Number of threads (Default: 10 threads)")
    
    parser.add_argument("-rt", dest="retries", 
                        metavar="<retries>", 
                        type=int, default=5, 
                        help="Number of retries (Default: 5 times)")
    
    parser.add_argument("--timeout", dest="timeout", 
                        metavar="<timeout>", 
                        type=int, default=30,
                        help="Set timeout (Default: 30 seconds)")

    parser.add_argument("-s", "--source", dest="source",
                        metavar="<sources>",
                        default=','.join(ALL_SOURCES), 
                        help="Sources used (Default: All supported sources)")

    parser.add_argument("-ls", "--list-sources", dest="list_sources",
                        action="store_true", 
                        help="List all supported sources and exit")

    parser.add_argument("--silent", dest="silent", default=None,
                        action="store_true", help="No banner")

    args = parser.parse_args()

    if args.list_sources:
        list_sources(ALL_SOURCES, API_KEY_SOURCES)
        sys.exit(0)

    if args.domain is None:
        parser.error("The following arguments are required: -d")
    
    return args

def parse_source(sources_str):
    sources = []
    for s in sources_str.split(','):
        name = s.lower().strip()

        if not name or name not in ALL_SOURCES:
            continue

        if (name not in sources):
            sources.append(name)

    return sources

def run_sources(domain, sources, retries, timeout, verbose, thread):
    result = set()
    valid = []
    for s in sources:
        if s in ALL_SOURCES:
            valid.append(s)

    with ThreadPoolExecutor(max_workers=thread) as executor:
        futures = {
            executor.submit(SOURCE_FUNCTION[s], domain, retries, timeout, verbose): 
            s for s in valid
        }

        try:
            for f in as_completed(futures):
                source = futures[f]
                try:
                    subs = f.result()
                except Exception as e:
                    print(f"[!] [{source_color(source)}] Unexpected error: {e}, skipping...\n")
                    continue

                if subs is not None:

                    if (verbose):
                        print(f"[*] [{source_color(source)}] Found {len(subs)} subdomain(s)\n")

                    result |= subs
        except KeyboardInterrupt:
            print("[!] Exit by user.")
            os._exit(130)

    return result

def starting(silent, domain, sources, thread, retries, timeout):
    print()
    if not silent:
        print(rgb_ansi(102, 255, 255) + BANNER + RESET_COLOR)

    config_info = (f"│ {rgb_ansi(102, 255, 255)}Target:{rgb_ansi(255, 255, 255)} {domain} " 
                   f"│ {rgb_ansi(102, 255, 255)}Sources:{rgb_ansi(255, 255, 255)} {sources} " 
                   f"│ {rgb_ansi(102, 255, 255)}Thread:{rgb_ansi(255, 255, 255)} {thread} " 
                   f"│ {rgb_ansi(102, 255, 255)}Retries:{rgb_ansi(255, 255, 255)} {retries} "
                   f"│ {rgb_ansi(102, 255, 255)}Timeout:{rgb_ansi(255, 255, 255)} {timeout} │")
    
    width = 59 + len(str(domain)) + len(str(sources)) + len(str(thread)) + len(str(retries)) + len(str(timeout))
    
    line_1 = f"┌{'─' * (width - 2)}┐"
    line_2 = f"└{'─' * (width - 2)}┘"

    print(rgb_ansi(255, 255, 255) + f"{line_1}\n{config_info}\n{line_2}")
    print()

    print(f"[+] Tip: Add your API keys to config/api_key.yaml for better results.")
    print(("─" * 40).center(64))
    print()
    time.sleep(0.5)
    print(f"[*] Starting enumeration for {domain}...\n")
    time.sleep(1)
    return


def main():
    args = get_arguments()
    sources = parse_source(args.source)

    starting(args.silent, args.domain, len(sources), args.thread, args.retries, args.timeout)

    if not sources:
        print("[!] No valid source selected. Use --list-sources to see supported sources.")
        sys.exit(1)

    all_subdomains = run_sources(args.domain, sources, args.retries, args.timeout, args.verbose, args.thread)

    all_subdomains = sorted(all_subdomains)

    if (args.output_file):
        save_to_file(all_subdomains, args.output_file)

    for sub in all_subdomains:
        print(sub)

    if len(all_subdomains):
        print(f"\n[*] Found {len(all_subdomains)} subdomain(s)")
    else:
        print(f"\n[!] Found {len(all_subdomains)} subdomain(s)")

if __name__ == "__main__":
    try:
        main()

    except KeyboardInterrupt:
        pass