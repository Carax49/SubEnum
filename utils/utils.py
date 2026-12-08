import requests
import time


def get_with_retry(url, params=None, headers=None, retries=5, timeout=60, verbose=False, source_name="source"):
    for attempt in range(1, retries + 1):
        try:
            response = requests.get(url, params=params, headers=headers, timeout=timeout)
            response.raise_for_status()
            return response
        
        except requests.exceptions.HTTPError as e:
            if verbose:
                print(f"[{attempt}/{retries}] [{source_name}] HTTPError: {e}\n")

        except requests.exceptions.Timeout as e:
            if verbose:
                print(f"[{attempt}/{retries}] [{source_name}] TimeoutError: {e}\n")

        except Exception as e:
            if verbose:
                print(f"[{attempt}/{retries}] [{source_name}] Error: {e}\n")

        if attempt < retries:
            time.sleep(3 * attempt)

    if verbose:
        print(f"[-] [{source_name}]: unreachable after {retries} retries, skipping...\n")

    return None

def save_to_file(subdomains, filepath):
    with open(filepath, 'w') as out_file:
        for sub in subdomains:
            out_file.write(sub + '\n')

def list_sources(all_sources):
    line = f"{'─'*7} Supported Sources {'─'*7}\n"
    print(line)
    for s in all_sources:
        print(s)
    print()
    print('─'*len(line))
    print()