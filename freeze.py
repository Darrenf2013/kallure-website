"""Build the live website as plain files for GitHub Pages.

GitHub Pages can only serve ready-made files, not run Python, so this renders
every page of the Flask site once and saves the result in docs/, ready to
publish. Run it after any change to the site:

    python freeze.py

then commit and push the docs/ folder. GitHub Pages serves the main branch's
docs/ folder (Settings > Pages).
"""
import base64
import hashlib
import re
import shutil
from pathlib import Path

from main import app

# The live web address. Change this if the domain is ever different.
DOMAIN = "kallure.ie"

OUT = Path(__file__).parent / "docs"

# Page address on the site -> file it is saved as. GitHub Pages serves
# nails.html at /nails, so the links on the site work unchanged.
PAGES = {
    "/": "index.html",
    "/nails": "nails.html",
    "/brows-and-lashes": "brows-and-lashes.html",
    "/about": "about.html",
    "/privacy": "privacy.html",
    "/robots.txt": "robots.txt",
    "/sitemap.xml": "sitemap.xml",
}


def check_csp(html):
    """Stop the build if the inline script no longer matches its hash in the security policy."""
    script = re.search(rb"<script>(.*?)</script>", html, re.S).group(1)
    digest = base64.b64encode(hashlib.sha256(script).digest())
    if b"sha256-" + digest not in html:
        raise SystemExit("The inline script in base.html changed: update its sha256 hash in the "
                         "Content-Security-Policy meta tag to 'sha256-" + digest.decode() + "'")


def build():
    app.config["TRUSTED_HOSTS"] = [DOMAIN, f"www.{DOMAIN}"]
    client = app.test_client()

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()

    for route, filename in PAGES.items():
        response = client.get(route, base_url=f"https://{DOMAIN}")
        if response.status_code != 200:
            raise SystemExit(f"{route} returned {response.status_code}, so nothing was published")
        if filename.endswith(".html"):
            check_csp(response.data)
        (OUT / filename).write_bytes(response.data)
        print(f"  {route:<18} -> docs/{filename}")

    # Old /contact links go to the visit details on the About page
    (OUT / "contact.html").write_text(
        '<!DOCTYPE html><meta charset="utf-8"><title>K. Allure</title>'
        '<meta http-equiv="refresh" content="0; url=/about#visit">'
        '<link rel="canonical" href="/about#visit">'
        '<a href="/about#visit">Find K. Allure</a>\n'
    )

    shutil.copytree(Path(__file__).parent / "static", OUT / "static")
    (OUT / "CNAME").write_text(DOMAIN + "\n")     # tells GitHub Pages the domain
    (OUT / ".nojekyll").write_text("")            # serve files exactly as they are
    print(f"Built the site for https://{DOMAIN} in docs/")


if __name__ == "__main__":
    build()
