import requests
import time
import os
import yaml
from dotenv import load_dotenv

RESET_COLOR = "\033[0m"
RETRYABLE_STATUS = [408, 425, 429, 500, 502, 503, 504]

def rgb_ansi(r, g, b):
    return f"\033[38;2;{r};{g};{b}m"

def source_color(source):
    return f"{rgb_ansi(0, 191, 255)}{source}{rgb_ansi(255, 255, 255)}"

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

            if status_code not in RETRYABLE_STATUS:
                if verbose:
                    if response.status_code in (401, 403):
                        print(f"[!] [{source_color(source_name)}] HTTP {response.status_code}: Access denied. Check your API key, skipping...\n")
                    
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
    load_dotenv()

    api_keys = {}
    key_name =  source.upper() + '_KEY'

    if os.environ.get(key_name):
        return os.environ.get(key_name)

    try:
        with open('config/api_key.yaml', 'r') as f:
            api_keys = yaml.safe_load(f)
            
            if api_keys.get(key_name):
                return api_keys.get(key_name)

    except Exception as e:
        print("[!] [WARNNING] Can not load config/api_key.yaml\n")
        print(e)

    return None

def save_to_file(subdomains, filepath):
    try:
        with open(filepath, 'w') as out_file:
            for sub in subdomains:
                out_file.write(sub + '\n')

    except FileNotFoundError:
        print(f"[!] Can not write output to {filepath}. Check your path again!")

    except PermissionError:
        print(f"[!] Can not write output to {filepath}. Permission Denied!")

def list_sources(all_sources):
    line = f"{'─'*7} Supported Sources {'─'*7}\n"
    print(line)
    for s in all_sources:
        print(s)
    print()
    print('─'*len(line))
    print()