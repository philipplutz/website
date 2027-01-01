"""Tidies the site search after `quarto render` (_site/search.json).

- drops the "Cite", "Related" and "Explore interactively" sections of the article pages: they only repeat
  the titles of this or other articles, or an app that has an entry of its own
- adds the apps and the datasets as entries of their own, with names that say what they are about
- marks the German page as German
Everything is read from the finished pages, so new datasets and apps are included without a change here.
If anything fails, the search stays as Quarto made it.
"""
import json, re, sys
from html import unescape
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "_site"
INDEX = SITE / "search.json"


def text(markup):
    markup = re.sub(r"<(script|style)\b.*?</\1>", " ", markup, flags=re.S)
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", markup))).strip()


def cards(page, lead):
    """App cards: title from the card, link to the app itself when it is on this site, otherwise to the card."""
    html = (SITE / page).read_text(encoding="utf-8")
    starts = list(re.finditer(r'<div id="([^"]+)" class="app-card"[^>]*>', html))
    for m in starts:
        part = re.split(r'<div id="[^"]+" class="app-card"|</section>|<h2', html[m.end():], maxsplit=1)[0]
        name = re.search(r'<p class="app-title">(.*?)</p>', part, re.S)
        if not name:
            continue
        body = text(part)
        tool = re.search(r"(\w+ Explorer), based on", body)
        title = text(name.group(1))
        title = f"{title} ({tool.group(1)})" if tool else f"{lead}: {title}"
        link = re.search(r'href="https://philipplutz\.org/([\w-]+)/["?]', part)
        href = f"{link.group(1)}/index.html" if link and page == "data.html" else f"{page}#{m.group(1)}"
        yield {"objectID": href, "href": href, "title": title, "section": "", "text": body.replace("Open the app", "").replace(text(name.group(1)), "", 1).strip()}


def datasets():
    html = (SITE / "data.html").read_text(encoding="utf-8")
    for m in re.finditer(r'<section id="([^"]+)" class="level3[^"]*"[^>]*>(.*?)</section>', html, re.S):
        head = re.search(r"<h3[^>]*>(.*?)</h3>", m.group(2), re.S)
        if not head or 'class="app-card"' in m.group(2):
            continue
        href = f"data.html#{m.group(1)}"
        yield {"objectID": href, "href": href, "title": "Data", "section": text(head.group(1)),
               "text": text(m.group(2)[head.end():])}


def main():
    index = json.loads(INDEX.read_text(encoding="utf-8"))
    kept = [e for e in index if not (e["href"].startswith("publications/") and e["section"] in {"Cite", "Related", "Explore interactively"})]
    for e in kept:
        if e["href"].split("#")[0] == "de/index.html":
            e["title"] = "Philipp Lutz (Deutsch)"
        if e["href"] in {"data.html#policy-datasets", "data.html#survey-data"}:
            e["text"] = e["section"]   # every dataset below has an entry of its own
    apps = list(cards("data.html", "Self-test")) + list(cards("de/index.html", "Selbsttest"))
    data = list(datasets())
    if len(apps) < 4 or len(data) < 5 or len(kept) < 100:
        return print(f"Search left as it was: {len(apps)} apps, {len(data)} datasets, {len(kept)} entries look wrong")
    INDEX.write_text(json.dumps(apps + data + kept, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Search: {len(index)} entries, {len(index) - len(kept)} repetitions dropped, {len(apps)} apps and {len(data)} datasets added")


try:
    main()
except Exception as err:   # never stop the deployment because of this
    print(f"Search left as it was ({err})", file=sys.stderr)
