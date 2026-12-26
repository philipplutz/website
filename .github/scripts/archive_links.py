"""Saves Philipp's own posts, short articles and policy papers in the Internet Archive (web.archive.org).
Reads the outside links in the sections "Policy papers" and "Short articles & blog posts" of engagement.qmd and
the blog posts in publications.qmd. Media coverage is left out. A page archived within the last 60 days is skipped.
Changes nothing on the website; the result is a table in the summary of the run."""
import datetime as dt, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

UA = {"User-Agent": "philipplutz.org link archiving (+https://philipplutz.org)"}
SKIP_LABEL = re.compile(r"media coverage|interview|committee report|summary \(", re.I)
SKIP_HOST = re.compile(r"(^|\.)(philipplutz\.(org|github\.io)|doi\.org|youtube\.com|srf\.ch|bazonline\.ch)$")
LINK = re.compile(r"\[((?:[^\[\]]|\[[^\[\]]*\])*)\]\((https?://[^)\s]+)\)")


def collect():
    e = open("engagement.qmd", encoding="utf-8").read()
    part = lambda a, b: e.split(a, 1)[1].split(b, 1)[0]
    text = part("## Policy papers", "\n## ") + part("## Short articles & blog posts", "\n## Recent media")
    text += "\n".join("[%s](%s)" % m for l in open("publications.qmd", encoding="utf-8")
                      for m in LINK.findall(l) if "blog" in m[0].lower())
    urls = []
    for label, url in LINK.findall(text):
        url = url.split("#")[0]
        if SKIP_LABEL.search(label) or SKIP_HOST.search(urllib.parse.urlparse(url).netloc):
            continue
        if url not in urls:
            urls.append(url)
    return urls


def get(url, timeout=150):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout)


def latest(url):
    """Date of the newest working copy, or None."""
    q = "https://web.archive.org/cdx/search/cdx?" + urllib.parse.urlencode(
        {"url": url, "output": "json", "filter": "statuscode:200", "limit": "-1", "fl": "timestamp"})
    for i in range(3):
        try:
            rows = json.load(get(q, 60))
            return dt.datetime.strptime(rows[-1][0][:8], "%Y%m%d").date() if len(rows) > 1 else None
        except Exception:
            time.sleep(10 * (i + 1))
    return None


def main():
    urls = collect()
    if "--list" in sys.argv:
        print("\n".join(urls)); print(len(urls)); return
    today, out = dt.date.today(), []
    for u in urls:
        d = latest(u)
        if d and (today - d).days <= 60:
            res = f"already archived ({d})"
        else:
            err = ""
            for i in range(3):
                try:
                    get("https://web.archive.org/save/" + u).read(1000); err = ""; break
                except urllib.error.HTTPError as x:
                    err = f"HTTP {x.code}"; time.sleep(60 if x.code == 429 else 15)
                except Exception as x:
                    err = type(x).__name__; time.sleep(15)
            time.sleep(8)
            n = latest(u)
            res = f"saved ({n})" if n and (today - n).days <= 2 else \
                  f"NOT SAVED now{' (' + err + ')' if err else ''}; newest copy: {n or 'none'}"
        print(res, "|", u, flush=True)
        out.append(f"| {res} | {u} | https://web.archive.org/web/{u} |")
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
            f.write("| Result | Page | Archived copy |\n|---|---|---|\n" + "\n".join(out) + "\n")


main()
