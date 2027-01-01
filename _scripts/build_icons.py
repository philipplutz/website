"""Cuts the icon font in the finished site (_site/fonts/bootstrap-icons.woff2) to the icons the site uses:
about 6 KB in place of 128 KB. Runs after `quarto render`. The full font stays in fonts/, so a new icon needs
no extra step, and if anything here fails, the site keeps the full font.
"""
import io, re, sys
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "_site"
FONT = SITE / "fonts" / "bootstrap-icons.woff2"


def main():
    try:
        from fontTools import subset
        from fontTools.ttLib import TTFont
        import brotli  # noqa: F401  (needed for woff2)
    except ImportError as err:
        return print(f"Icon font not cut ({err}): the full font stays")
    css = SITE / "site_libs" / "bootstrap" / "bootstrap-icons.css"
    codes = {n: int(c, 16) for n, c in re.findall(
        r'\.bi-([a-z0-9-]+)::before\s*\{\s*content:\s*"\\([0-9a-f]+)"', css.read_text(encoding="utf-8"))}
    used = set()
    for f in SITE.rglob("*"):
        if f.suffix not in {".html", ".js", ".css", ".json", ".yml", ".xml", ".svg"} or f == css:
            continue
        text = f.read_text(encoding="utf-8", errors="ignore")
        used |= {codes[n] for n in re.findall(r"\bbi-([a-z0-9-]+)", text) if n in codes}
        used |= {int(c, 16) for c in re.findall(r"\\(f[0-9a-fA-F]{3})\b", text)} & set(codes.values())
    if len(used) < 40:
        return print(f"Icon font not cut: only {len(used)} icons found, that looks wrong")
    before = FONT.stat().st_size
    font = TTFont(FONT)
    cut = subset.Subsetter(subset.Options())
    cut.populate(unicodes=used)
    cut.subset(font)
    missing = used - set(font.getBestCmap())
    if missing:
        return print(f"Icon font not cut: {len(missing)} icons would be missing")
    font.flavor = "woff2"
    out = io.BytesIO()
    font.save(out)
    FONT.write_bytes(out.getvalue())
    # Quarto's own style sheet loads its full copy of the font (176 KB) on some pages: point it to the cut one
    text = css.read_text(encoding="utf-8")
    text, n = re.subn(r'url\("\./bootstrap-icons\.woff[^"]*"\)\s*format\("woff"\)', 'url("../../fonts/bootstrap-icons.woff2") format("woff2")', text)
    css.write_text(text, encoding="utf-8")
    print(f"Icon font: {n} link(s) in Quarto's style sheet changed")
    print(f"Icon font: {len(used)} icons, {before // 1024} KB -> {len(out.getvalue()) / 1024:.1f} KB")


try:
    main()
except Exception as err:   # never stop the deployment because of this
    print(f"Icon font not cut ({err}): the full font stays", file=sys.stderr)
