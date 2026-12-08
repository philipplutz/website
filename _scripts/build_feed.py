#!/usr/bin/env python3
"""Build news.xml, an RSS 2.0 feed of the News page (news.qmd).

Run from the repository root: python3 _scripts/build_feed.py
The deploy workflow runs it before every render, so the feed follows news.qmd automatically.
Each item in news.qmd is one list line of the form
  - <span class="news-date">2 Nov 2026</span><span class="news-type">Team</span><span class="news-text">... <span class="news-links">[Label](url) · ...</span></span>
"""
import html
import re
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from pathlib import Path

SITE = "https://philipplutz.org/"
TITLE = "Philipp Lutz: News"
DESCRIPTION = "News on publications, projects and grants of Philipp Lutz."
ROOT = Path(__file__).resolve().parent.parent
CET = timezone(timedelta(hours=1))

LINE = re.compile(
    r'^- <span class="news-date">(?P<date>[^<]+)</span>'
    r'<span class="news-type">(?P<type>[^<]+)</span>'
    r'<span class="news-text">(?P<body>.*)</span>\s*$'
)
LINKS = re.compile(r'\s*<span class="news-links">(?P<links>.*?)</span>\s*$')
MDLINK = re.compile(r'\[([^\]]+)\]\(([^)\s]+)\)')
EMPH = re.compile(r'(?<![\w*])\*([^*]+)\*(?![\w*])')


def absolute(url):
    if re.match(r'^(https?:|mailto:)', url):
        return url
    url = url.lstrip("/")
    url = re.sub(r'\.qmd(?=$|#)', '.html', url)
    return SITE + url


def md_to_html(text):
    text = html.escape(text, quote=False)
    text = MDLINK.sub(lambda m: f'<a href="{html.escape(absolute(m.group(2)))}">{m.group(1)}</a>', text)
    return EMPH.sub(r'<em>\1</em>', text)


def plain(text):
    text = MDLINK.sub(r'\1', text)
    return EMPH.sub(r'\1', text)


def title_of(kind, text):
    """Type plus the item up to its first colon outside quotation marks (or a short cut)."""
    t = plain(text).strip()
    quoted = re.match(r'^\u201c(.+?)\u201d', t)
    if quoted:  # an article: its title is the clearest feed title
        return f"{kind}: {quoted.group(1)}"
    depth, cut = 0, None
    for i, ch in enumerate(t):
        if ch == "“":
            depth += 1
        elif ch == "”":
            depth = max(0, depth - 1)
        elif ch == ":" and depth == 0 and t[i + 1:i + 2] == " ":
            cut = i
            break
    head = t[:cut] if cut else t
    if len(head) > 160:
        head = head[:157].rsplit(" ", 1)[0] + "…"
    return f"{kind}: {head.rstrip('.')}"


def main():
    src = (ROOT / "news.qmd").read_text(encoding="utf-8")
    items, seen = [], {}
    for line in src.splitlines():
        m = LINE.match(line)
        if not m:
            continue
        date = datetime.strptime(m["date"].strip(), "%d %b %Y").replace(hour=9, tzinfo=CET)
        body, links = m["body"], ""
        lm = LINKS.search(body)
        if lm:
            links, body = lm["links"], body[:lm.start()]
        first = MDLINK.search(links)
        link = absolute(first.group(2)) if first else SITE + "news.html"
        key = f'{date:%Y-%m-%d}-{m["type"].strip().lower()}'
        seen[key] = seen.get(key, 0) + 1
        if seen[key] > 1:
            key += f"-{seen[key]}"
        desc = md_to_html(body.strip())
        if links:
            desc += "<br>" + md_to_html(links.strip())
        items.append(
            "    <item>\n"
            f"      <title>{html.escape(title_of(m['type'].strip(), body))}</title>\n"
            f"      <link>{html.escape(link)}</link>\n"
            f"      <guid isPermaLink=\"false\">philipplutz.org/news/{key}</guid>\n"
            f"      <pubDate>{format_datetime(date)}</pubDate>\n"
            f"      <category>{html.escape(m['type'].strip())}</category>\n"
            f"      <description><![CDATA[{desc}]]></description>\n"
            "    </item>"
        )
    dates = re.findall(r"<pubDate>(.*?)</pubDate>", "\n".join(items))
    last = dates[0] if dates else format_datetime(datetime.now(CET))
    feed = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n'
        "  <channel>\n"
        f"    <title>{TITLE}</title>\n"
        f"    <link>{SITE}news.html</link>\n"
        f"    <description>{DESCRIPTION}</description>\n"
        "    <language>en-gb</language>\n"
        f"    <lastBuildDate>{last}</lastBuildDate>\n"
        f'    <atom:link href="{SITE}news.xml" rel="self" type="application/rss+xml"/>\n'
        + "\n".join(items) + "\n"
        "  </channel>\n"
        "</rss>\n"
    )
    (ROOT / "news.xml").write_text(feed, encoding="utf-8")
    print(f"news.xml: {len(items)} items")


if __name__ == "__main__":
    main()
