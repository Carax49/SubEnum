import requests
import time

from email.utils import parsedate_to_datetime
from datetime import datetime, timezone

from utils.output import source_color

USER_AGENT = "SubTracer/1.0"

RETRYABLE_STATUS = [408, 425, 429, 500, 502, 503, 504]
MAX_RETRY_AFTER = 120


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
