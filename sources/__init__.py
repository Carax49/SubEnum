"""
Source registry.

To add a new source:
  1. Create sources/<name>.py with NAME, NEEDS_KEY and get_subdomains(domain, retries, timeout, verbose)
  2. Import it below and add it to ALL
"""

from . import crtsh
from . import virustotal
from . import waybackmachine
from . import alienvaultotx
from . import dnsdumpster
from . import hackertarget
from . import scanmalware
from . import certspotter
from . import anubisdb
from . import urlscan
from . import rapiddns
from . import thc
from . import myssl
from . import sitedossier
from . import dnsrepo
from . import shodan
from . import censys

ALL = [
    crtsh,
    virustotal,
    waybackmachine,
    alienvaultotx,
    dnsdumpster,
    hackertarget,
    scanmalware,
    certspotter,
    anubisdb,
    urlscan,
    rapiddns,
    thc,
    myssl,
    sitedossier,
    dnsrepo,
    shodan,
    censys,
]

# name -> module
SOURCES = {module.NAME: module for module in ALL}
