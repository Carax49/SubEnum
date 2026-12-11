import os
import yaml
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_FILE = BASE_DIR / "config" / "api_key.yaml"

load_dotenv(BASE_DIR / ".env")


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
