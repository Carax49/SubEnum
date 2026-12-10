import requests
import time
import os
import yaml
from pathlib import Path
from dotenv import load_dotenv

from email.utils import parsedate_to_datetime
from datetime import datetime, timezone

RESET_COLOR = "\033[0m"
RETRYABLE_STATUS = [408, 425, 429, 500, 502, 503, 504]

BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_FILE = BASE_DIR / "config" / "api_key.yaml"

load_dotenv(BASE_DIR / ".env")

MAX_RETRY_AFTER = 120


def rgb_ansi(r, g, b):
    return f"\033[38;2;{r};{g};{b}m"

def source_color(source):
    return f"{rgb_ansi(0, 191, 255)}{source}{rgb_ansi(255, 255, 255)}"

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

def parse_retry_after(response):
    value = response.headers.get("Retry-After") if response is not None else None
    if not value:
        return None
    
    try:
        return max(0, int(value))
    
    except ValueError:
        try:
            dt = parsedate_to_datetime(value)
            return max(0, (dt - datetime.now(timezone.utc)).total_seconds())
        
        except (TypeError, ValueError):
            return None

def get_with_retry(url, params=None, headers=None, retries=5, timeout=30, verbose=False, source_name="source"):
    for attempt in range(1, retries + 1):
        try:
            response = requests.get(url, params=params, headers=headers, timeout=timeout)
            response.raise_for_status()
            return response
        
        except requests.exceptions.HTTPError as e:
            status_code = e.response.status_code if e.response is not None else None

            if verbose:
                print(f"[{attempt}/{retries}] [{source_color(source_name)}] HTTPError: {e}\n")

            if status_code == 429:
                wait_429 = parse_retry_after(e.response)

                if wait_429 is not None:
                    if wait_429 > MAX_RETRY_AFTER:
                        if verbose:
                            print(f"[-] [{source_color(source_name)}] Rate limit/quota exceeded (Retry after: {wait_429:.2f} (s)), skipping...\n")

                        return None
                    
                    if attempt < retries:
                        if verbose:
                            print(f"[{attempt}/{retries}] [{source_color(source_name)}] "
                                f"HTTP 429, waiting {wait_429:.2f}s...\n")
                            
                        time.sleep(wait_429)
                    continue    

            if status_code not in RETRYABLE_STATUS:
                if verbose:
                    if status_code in (401, 403):
                        print(f"[!] [{source_color(source_name)}] HTTP {status_code}: Access denied. Check your API key, skipping...\n")
                    
                    else:
                        print(f"[!] [{source_color(source_name)}] Something went wrong, skipping...\n")

                return None

        except requests.exceptions.Timeout as e:
            if verbose:
                print(f"[{attempt}/{retries}] [{source_color(source_name)}] TimeoutError: {e}\n")

        except Exception as e:
            if verbose:
                print(f"[{attempt}/{retries}] [{source_color(source_name)}] Error: {e}\n")

        if attempt < retries:
            wait = 2 ** attempt
            time.sleep(min(wait, timeout))

    if verbose:
        print(f"[-] [{source_color(source_name)}]: Unreachable after {retries} retries, skipping...\n")

    return None

def load_api_key(source):
    key_name = source.upper() + "_KEY"

    value = os.environ.get(key_name)
    if value:
        return value

    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            api_keys = yaml.safe_load(f) or {}
        return api_keys.get(key_name) or None

    except FileNotFoundError:
        return None

    except (yaml.YAMLError, OSError, AttributeError) as e:
        print(f"[!] [WARNING] Cannot load {CONFIG_FILE}: {e}\n")
        return None

def save_to_file(subdomains, filepath):
    try:
        with open(filepath, 'w', encoding="utf-8") as out_file:
            for sub in subdomains:
                out_file.write(sub + '\n')

    except FileNotFoundError:
        print(f"[!] Can not write output to {filepath}. Check your path again!")

    except PermissionError:
        print(f"[!] Can not write output to {filepath}. Permission Denied!")

    except IsADirectoryError:
        print(f"[!] Can not write output to {filepath}. It is a directory!")

    except OSError as e:
        print(f"[!] Can not write output to {filepath}. {e}")

def list_sources(all_sources, api_key_sources=()):
    line = f"{'─'*7} Supported Sources {'─'*7}\n"
    print(line)

    width = len(line) - 4

    for s in all_sources:
        mark = "[*]" if s in api_key_sources else "[ ]"
        print(f"{s.ljust(width)}{mark}")

    print()
    print(f"Total: {len(all_sources)} source\n")
    print("[*] = API key required\n")
    print('─'*len(line))
    print()