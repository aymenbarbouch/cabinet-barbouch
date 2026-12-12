"""Cloudflare Pages build command: python3 cloudflare.py. Output: release."""
import os
import subprocess
import sys
from urllib.parse import urlsplit

if os.getenv("CF_PAGES_BRANCH") != "main":
    sys.exit("No automatic preview deployments. Review locally.")
if os.getenv("BARBOUCH_PUBLISH") != "approved":
    sys.exit("Publication pending approval.")
origin = os.getenv("SITE_ORIGIN", "").rstrip("/")
url = urlsplit(origin)
if url.scheme != "https" or not url.hostname or url.netloc != url.hostname or url.path or url.query or url.fragment:
    sys.exit("Set SITE_ORIGIN to the approved HTTPS origin.")
subprocess.run([sys.executable, "build.py", origin], check=True)
