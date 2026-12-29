"""Runs after every render (post-render in _quarto.yml).
Adds a short fingerprint of styles.css to each link to it (styles.css?v=1a2b3c4d). The fingerprint changes with the
file, so browsers load a changed design at once and do not show a page with the older styles they have stored."""
import hashlib
import pathlib
import re

site = pathlib.Path("_site")
css = site / "styles.css"
if css.exists():
    v = hashlib.sha256(css.read_bytes()).hexdigest()[:8]
    for page in site.rglob("*.html"):
        html = page.read_text(encoding="utf-8")
        new = re.sub(r'(<link rel="stylesheet" href="(?:/|(?:\.\./)*)styles\.css)(?:\?v=\w+)?"', rf'\1?v={v}"', html)
        if new != html:
            page.write_text(new, encoding="utf-8")
