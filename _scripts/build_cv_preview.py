"""Renders the first page of cv.pdf to cv-preview.jpg.

Phones cannot show a multi-page PDF inside a web page, so the CV page shows this
preview on small screens, linking to the full PDF. Runs at every build, so the
preview follows each new cv.pdf. Needs PyMuPDF (pip install pymupdf).
"""
from pathlib import Path
import pymupdf

ROOT = Path(__file__).resolve().parent.parent
doc = pymupdf.open(ROOT / "cv.pdf")
page = doc[0]
zoom = 720 / page.rect.width                      # 720 px wide
clip = pymupdf.Rect(0, 0, page.rect.width, page.rect.height * 0.75)   # top three quarters: the page shows only that
pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), clip=clip, alpha=False)
pix.save(ROOT / "cv-preview.jpg", jpg_quality=75)
print(f"cv-preview.jpg: {pix.width}x{pix.height}")
