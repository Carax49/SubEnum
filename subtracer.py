#!/usr/bin/env python3

import argparse
import sys
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from sources import SOURCES

from utils.output import list_sources, save_to_file
from utils.output import RESET_COLOR, rgb_ansi, source_color, tool_name_color
from utils.dns_resolver import resolve_subdomains, DNS_THREADS
from utils.banner import BANNER
from utils.config import TOOL_NAME


SOURCE_FUNCTION = {name: module.get_subdomains for name, module in SOURCES.items()}
ALL_SOURCES = list(SOURCES)
API_KEY_SOURCES = {name for name, module in SOURCES.items() if module.NEEDS_KEY}

def get_arguments():
    parser = argparse.ArgumentParser(
        usage="%(prog)s -d <domain> [options]",
        formatter_class=lambda prog: argparse.HelpFormatter(prog, max_help_position=50)
    )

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

    parser.add_argument("-dr", "--dns_resolver", dest="dns_resolver",
                        action="store_true",
                        help="Only keep subdomains that resolve (DNS lookup)")

    parser.add_argument("-ls", "--list-sources", dest="list_sources",
                        action="store_true", 
                        help="List all supported sources and exit")

    parser.add_argument("--silent", dest="silent", default=None,
                        action="store_true", help="Only show the start message and the found subdomains")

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

def run_sources(domain, sources, retries, timeout, verbose, thread, silent=False):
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
                    subs = f.result() or set()
                except Exception as e:
                    if verbose:
                        print(f"[!] [{source_color(source)}] Unexpected error: {e}, skipping...\n")
                    subs = set()

                if not silent:
                    print(f"[*] [{source_color(source)}] Found {len(subs)} subdomain(s)\n")
                result |= subs

        except KeyboardInterrupt:
            print(f"[!] [{tool_name_color(TOOL_NAME)}] Exit by user.")
            os._exit(130)

    return result

def starting(domain, sources, thread, retries, timeout):
    print()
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

    print(f"[*] [{tool_name_color(TOOL_NAME)}] Tip: Add your API keys to config/api_key.yaml for better results.")
    print()
    time.sleep(0.5)
    print(f"[*] [{tool_name_color(TOOL_NAME)}] Starting enumeration for {domain}...\n")
    time.sleep(1)
    return


def main():
    args = get_arguments()
    sources = parse_source(args.source)

    if args.silent:
        args.verbose = False

    starting(args.domain, len(sources), args.thread, args.retries, args.timeout)

    if not sources:
        print(f"[!] [{tool_name_color(TOOL_NAME)}] No valid source selected. Use --list-sources to see supported sources.")
        sys.exit(1)

    all_subdomains = run_sources(args.domain, sources, args.retries, args.timeout, args.verbose, args.thread, args.silent)

    if args.dns_resolver and all_subdomains:
        resolved = resolve_subdomains(all_subdomains, max(args.thread, DNS_THREADS), args.verbose, args.silent)
        all_subdomains = resolved.keys()

    all_subdomains = sorted(all_subdomains)

    for sub in all_subdomains:
        print(sub)

    print(f"\n[*] [{tool_name_color(TOOL_NAME)}] Found {len(all_subdomains)} subdomain(s)")

    if args.output_file and save_to_file(all_subdomains, args.output_file):
        print(f"[*] [{tool_name_color(TOOL_NAME)}] Saved results to {os.path.abspath(args.output_file)}")

if __name__ == "__main__":
    try:
        main()

    except KeyboardInterrupt:
        pass