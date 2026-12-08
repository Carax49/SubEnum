# **SubEnum**

*A tiny passive subdomain enumeration.*

## Status
*In development ...*

## Directory Layout

```bash
SubEnum
├── config
│   ├── __init__.py
│   ├── api_key.example.py
│   └── api_key.py
├── sources
│   ├── __init__.py
│   ├── alienvaultotx.py
│   ├── crtsh.py
│   ├── dnsdumpster.py
│   ├── virustotal.py
│   └── waybackmachine.py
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

#### Change file name (IMPORTANT)
```text
config/api_key.example -> config/api_key.py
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

```bash
usage: subenum.py [-h] [-d <domain>] [-o <output file>] [-v] [-t <threads>] [-rt <retries>] [--timeout <timeout>]
                  [-s <sources>] [--list-sources] [--silent]

options:
  -h, --help            show this help message and exit
  -d <domain>           Target domain
  -o <output file>      Output file
  -v                    Show verbose output
  -t <threads>          Number of threads (Default: 10 threads)
  -rt <retries>         Number of retries (Default: 5 times)
  --timeout <timeout>   Set timeout (Default: 30 seconds)
  -s, --source <sources>
                        Sources used
  --list-sources        List all supported sources and exit
  --silent              No banner
```