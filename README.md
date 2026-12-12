# SubTracer

*Passive subdomain enumeration from multiple public data sources, written in Python.*

## Status
*Under active development*

## Directory Layout

```bash
SubTracer
│
├── config
│   ├── __init__.py
│   └── api_key.yaml
├── requirements.txt
├── sources
│   ├── __init__.py
│   ├── alienvaultotx.py
│   ├── anubisdb.py
│   ├── censys.py
│   ├── certspotter.py
│   ├── crtsh.py
│   ├── dnsdumpster.py
│   ├── dnsrepo.py
│   ├── hackertarget.py
│   ├── myssl.py
│   ├── rapiddns.py
│   ├── scanmalware.py
│   ├── shodan.py
│   ├── sitedossier.py
│   ├── thc.py
│   ├── urlscan.py
│   ├── virustotal.py
│   └── waybackmachine.py
├── subtracer.py
└── utils
    ├── __init__.py
    ├── banner.py
    ├── config.py
    ├── dns_resolver.py
    ├── domain.py
    ├── network.py
    └── output.py
```

## Setup

#### Clone repo
```bash
git clone https://github.com/Carax49/SubTracer.git
cd SubTracer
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
python3 subtracer.py -h
```

This command will open help menu

```yaml
usage: subtracer.py -d <domain> [options]

options:
  -h, --help              show this help message and exit
  -d <domain>             Target domain
  -o <output file>        Output file
  -v                      Show verbose output
  -t <threads>            Number of threads (Default = 10 threads)
  -rt <retries>           Number of retries (Default = 5 times)
  --timeout <timeout>     Set timeout (Default = 30 seconds)
  -s, --source <sources>  Sources used (Default = All supported sources)
  -dr, --dns_resolver     Only keep subdomains that resolve (DNS lookup)
  -ls, --list-sources     List all supported sources and exit
  --silent                Only show the start message and the found subdomains
```

## Example
```bash
# Basic scan with all sources
python3 subtracer.py -d example.com

# Choose sources, save output, use 20 threads
python3 subtracer.py -d example.com -s crtsh,virustotal -o subs.txt -t 20

# List supported sources
python3 subtracer.py --list-sources
```

## License

This project is licensed under the [MIT License](LICENSE).