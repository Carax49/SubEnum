# **SubEnum**

*A tiny passive subdomain enumeration tool.*

## Status
*In development ...*

## Directory Layout

```bash
SubEnum
│
├── config
│   ├── __init__.py
│   └── api_key.yaml
├── requirements.txt
├── sources
│   ├── __init__.py
│   ├── alienvaultotx.py
│   ├── anubisdb.py
│   ├── certspotter.py
│   ├── crtsh.py
│   ├── dnsdumpster.py
│   ├── dnsrepo.py
│   ├── hackertarget.py
│   ├── myssl.py
│   ├── rapiddns.py
│   ├── scanmalware.py
│   ├── sitedossier.py
│   ├── thc.py
│   ├── urlscan.py
│   ├── virustotal.py
│   └── waybackmachine.py
├── subenum.py
└── utils
    ├── banner.py
    └── utils.py
```

## Setup

#### Clone repo
```bash
git clone https://github.com/Carax49/SubEnum.git
cd SubEnum
```

#### Activate virtual environment
```bash
python3 -m venv venv
source venv/bin/activate
```

#### Dependencies
```bash
pip install -r requirements.txt
```

## Usage
```bash
python3 subenum.py -h
```

This command will open help menu

```text
usage: subenum.py [-h] [-d <domain>] [-o <output file>] [-v] [-t <threads>] [-rt <retries>] [--timeout <timeout>]
                  [-s <sources>] [-ls] [--silent]

options:
  -h, --help            show this help message and exit
  -d <domain>           Target domain
  -o <output file>      Output file
  -v                    Show verbose output
  -t <threads>          Number of threads (Default: 10 threads)
  -rt <retries>         Number of retries (Default: 5 times)
  --timeout <timeout>   Set timeout (Default: 30 seconds)
  -s, --source <sources>
                        Sources used (Default: All supported sources)
  -ls, --list-sources   List all supported sources and exit
  --silent              No banner
```

## Example
```bash
# Basic scan with all sources
python3 subenum.py -d example.com

# Choose sources, save output, use 20 threads
python3 subenum.py -d example.com -s crtsh,virustotal -o subs.txt -t 20

# List supported sources
python3 subenum.py --list-sources
```

## License

This project is licensed under the [MIT License](LICENSE).