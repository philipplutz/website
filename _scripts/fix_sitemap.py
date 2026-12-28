"""Runs after every render (post-render in _quarto.yml).
Quarto builds sitemap.xml from file names, so the two landing pages are listed as /index.html and /de/index.html,
while their canonical addresses are / and /de/. This script lists the canonical addresses, and adds the two
web apps, which are copied into the site as they are and are therefore missing from Quarto's list."""
import re
from pathlib import Path

SITE = "https://philipplutz.org/"
APPS = ("mita/", "dublin/")
p = Path("_site/sitemap.xml")
if p.exists():      # a preview may render only some pages
    old = p.read_text(encoding="utf-8")
    new = re.sub(r"(<loc>\s*" + re.escape(SITE) + r"(?:[^<\s]*/)?)index\.html(\s*</loc>)", r"\1\2", old)
    for app in APPS:
        if f"<loc>{SITE}{app}</loc>" not in new and Path("_site", app, "index.html").exists():
            new = new.replace("</urlset>", f"  <url>\n    <loc>{SITE}{app}</loc>\n  </url>\n</urlset>")
    if new != old:
        p.write_text(new, encoding="utf-8")
