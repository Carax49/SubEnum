from .config import TOOL_NAME

RESET_COLOR = "\033[0m"


def rgb_ansi(r, g, b):
    return f"\033[38;2;{r};{g};{b}m"

def tool_name_color(tool_name):
    return f"{rgb_ansi(229, 203, 18)}{tool_name}{rgb_ansi(255, 255, 255)}"

def source_color(source):
    return f"{rgb_ansi(0, 191, 255)}{source}{rgb_ansi(255, 255, 255)}"

def save_to_file(subdomains, filepath):
    try:
        with open(filepath, 'w', encoding="utf-8") as out_file:
            for sub in subdomains:
                out_file.write(sub + '\n')

        return True

    except FileNotFoundError:
        print(f"[!] [{tool_name_color(TOOL_NAME)}] Can not write output to {filepath}. Check your path again!")

    except PermissionError:
        print(f"[!] [{tool_name_color(TOOL_NAME)}] Can not write output to {filepath}. Permission Denied!")

    except IsADirectoryError:
        print(f"[!] [{tool_name_color(TOOL_NAME)}] Can not write output to {filepath}. It is a directory!")

    except OSError as e:
        print(f"[!] [{tool_name_color(TOOL_NAME)}] Can not write output to {filepath}. {e}")

    return False

def list_sources(all_sources, api_key_sources=()):
    line = f"{'─'*7} Supported Sources {'─'*7}\n"
    print(line)
    print("[*] = API key required\n")
    width = len(line) - 4

    for s in sorted(all_sources):
        mark = "[*]" if s in api_key_sources else "[ ]"
        print(f"{s.ljust(width)}{mark}")

    print()
    print(f"Total: {len(all_sources)} sources\n")
    
    print('─'*len(line))
    print()
