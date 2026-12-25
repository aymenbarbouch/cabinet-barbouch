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


# Cloudflare Pages redirects .html and /index.html. Use the final URLs in
# internal links, hreflang, canonicals and the sitemap.
from pathlib import Path
import re
from urllib.parse import urljoin

root = Path("release")
def clean_link(match):
    href = match[1]
    if urlsplit(href).netloc and not href.startswith(origin + "/"):
        return match[0]
    target = urljoin(page_url, href)
    target = target.removesuffix("/index.html") + "/" if target.endswith("/index.html") else target.removesuffix(".html")
    return 'href="' + (target if href.startswith(origin + "/") else urlsplit(target).path) + '"'

for page in root.rglob("*.html"):
    page_url = origin + "/" + page.relative_to(root).as_posix()
    html = re.sub(r'href="([^"]+\.html)"', clean_link, page.read_text())
    if os.getenv("CABINET_MAIL_READY") == "yes":
        html = html.replace("Aymenbarbouch@pm.me", "contact@barbouchavocats.com")
    page.write_text(html)
sitemap = root / "sitemap.xml"
sitemap.write_text(sitemap.read_text().replace(".html</loc>", "</loc>"))
(root / "_routes.json").write_text('{"version":1,"include":["/api/contact"],"exclude":[]}')
(root / "_headers").write_text("""/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: SAMEORIGIN
  Permissions-Policy: camera=(), microphone=(), geolocation=()
""")
