"""Builds figures.qmd, the figure gallery, from publications.qmd.

Each card shows a figure from a publication's abstract, the publication's one-sentence
takeaway and a link to the article. Takeaways and figures are read from publications.qmd at
every build, so the gallery stays in step with the Publications page. To change which figures
appear, edit SECTIONS below (figure file names, in display order).
"""
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# False keeps the page unpublished (Quarto draft: not rendered, not in search or sitemap). Set to True to publish.
SHOW = False

# Research lines as on the About page; figures in display order
SECTIONS = [
    ("Migration policy-making", ["bartl_lutz2025.webp", "lutz2023_mobility.webp"]),
    ("Public opinion and perceptions", ["lutz_does2026.svg", "lutz_bitschnau2025.webp", "armingeon_lutz2023.svg"]),
    ("European migration governance", ["lutz_et_al2026_dublin.svg", "lutz_crum2026.svg"]),
    ("Migration in trade agreements", ["lavenex_et_al2023.svg", "lutz_et_al2026_rio.svg"]),
]

src = (ROOT / "publications.qmd").read_text(encoding="utf-8")
entries = re.split(r"\n(?=- \[\]\{)", src)


def find(fig):
    for e in entries:
        img = re.search(r'<img src="figures/' + re.escape(fig) + r'" alt="([^"]*)"[^>]*width="(\d+)" height="(\d+)"', e)
        if not img:
            continue
        head = re.match(r"- \[\]\{[^}]*\} (.*?) \((\d{4})\) (.*?)\. \*(.*?)\*", e)
        tk = re.search(r'<span class="pub-takeaway">(.*?)</span>', e)
        doi = re.search(r"\[DOI\]\((https://doi\.org/[^)]+)\)", e)
        names = re.findall(r"([A-Z][\w\-]+), [A-Z]\.", re.sub(r"\*\*", "", head.group(1)))
        who = names[0] if len(names) == 1 else f"{names[0]} &amp; {names[1]}" if len(names) == 2 else f"{names[0]} et al."
        return dict(alt=img.group(1), w=img.group(2), h=img.group(3), cite=f"{who} ({head.group(2)})",
                    journal=head.group(4), tk=tk.group(1) if tk else "", url=doi.group(1) if doi else "publications.html")
    raise SystemExit(f"build_figures.py: figure {fig} not found in publications.qmd")


out = ['---', 'title: "Findings at a glance"'] + ([] if SHOW else ['draft: true']) + [
       'description: "Key findings from the research of Philipp Lutz on migration policy, public opinion and European migration governance, one figure each."',
       'page-layout: full', '---', '',
       'Key findings from my research, one figure each. Click a figure to enlarge it.', '']
for title, figs in SECTIONS:
    out += [f"## {title}", "", "```{=html}", '<div class="fig-gallery">']
    for fig in figs:
        d = find(fig)
        out.append(
            f'<figure class="fg-card"><a class="fig-zoom fg-img" href="figures/{fig}">'
            f'<img src="figures/{fig}" alt="{d["alt"]}" width="{d["w"]}" height="{d["h"]}" loading="lazy"></a>'
            f'<figcaption><p class="fg-tk">{d["tk"]}</p>'
            f'<p class="fg-cite"><a href="{d["url"]}">{d["cite"]}, <em>{html.escape(d["journal"])}</em></a></p>'
            f'</figcaption></figure>')
    out += ["</div>", "```", ""]

(ROOT / "figures.qmd").write_text("\n".join(out), encoding="utf-8")
print(f"figures.qmd: {sum(len(f) for _, f in SECTIONS)} figures" + ("" if SHOW else " (hidden: draft)"))
