"""Runs after every render (post-render in _quarto.yml).
Quarto adds " – Philipp Lutz" to every browser title. The two landing pages already start with the name,
so the repeated ending is removed there."""
import re
for page in ("_site/index.html", "_site/de/index.html"):
    try:
        with open(page, encoding="utf-8") as f:
            html = f.read()
    except FileNotFoundError:      # a preview may render only some pages
        continue
    new = re.sub(r"<title>(Philipp Lutz – .*?) – Philipp Lutz</title>", r"<title>\1</title>", html, count=1)
    if new != html:
        with open(page, "w", encoding="utf-8") as f:
            f.write(new)
