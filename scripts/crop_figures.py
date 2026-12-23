#!/usr/bin/env python3
"""Crop the book's figures from the full-resolution page images into artwork/figures/.

    python3 scripts/crop_figures.py

    fig01.png, fig02.png   Figs. I and II, side by side on p. 70 (scan page 90)
    fig03.png              Van Manen's drawing of the four-dimensional globe, p. 133 (scan page 153), uncaptioned
    four-forms.jpg         the fold-out Table of the Four Forms (scan page 357), reduced

Each box was chosen by eye on the page image and holds the figure with some paper around it; the crop is then
trimmed to the ink and the paper whitened. Needs the page images (original/…page images.zip, see read_scan.py),
opj_decompress (brew install openjpeg) and Pillow.
"""
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
IMAGES = ROOT / "original" / "Tertium Organum (1922, 2nd American ed.) - page images.zip"
OUT = ROOT / "artwork" / "figures"

# name: (scan page, (left, top, right, bottom) in the full-resolution page image)
FIGURES = {
    "fig01": (90, (470, 560, 900, 1210)),         # (its caption, "Fig. I", starts at 1220)
    "fig02": (90, (1150, 550, 1745, 1222)),       # ("Fig. II" at 1229)
    "fig03": (153, (1262, 1992, 1790, 2512)),     # (the text runs round it on the left: up to x = 1231)
}
TABLE_PAGE = 357


def page_image(z, pdf, tmp):
    """Scan page `pdf` is leaf `pdf` of the scan (leaf 0 is a colour card the PDF leaves out)."""
    jp2 = sorted(n for n in z.namelist() if n.endswith(".jp2"))
    src, png = tmp / "page.jp2", tmp / f"p{pdf}.png"
    src.write_bytes(z.read(jp2[pdf]))
    subprocess.run(["opj_decompress", "-i", str(src), "-o", str(png)], capture_output=True, check=True)
    return Image.open(png).convert("L")


def whiten(im, paper):
    """Make the paper white and stretch the ink to black."""
    return im.point(lambda v: 255 if v > paper else int(v * 255 / paper))


def main():
    if not IMAGES.exists():
        sys.exit(f"Needs the page images: {IMAGES.relative_to(ROOT)} (see scripts/read_scan.py)")
    OUT.mkdir(parents=True, exist_ok=True)
    z = zipfile.ZipFile(IMAGES)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for name, (pdf, box) in FIGURES.items():
            region = page_image(z, pdf, tmp).crop(box)
            ink = region.point(lambda v: 255 if v < 110 else 0).getbbox()
            pad = 25
            fig = region.crop((max(0, ink[0] - pad), max(0, ink[1] - pad),
                               min(region.width, ink[2] + pad), min(region.height, ink[3] + pad)))
            fig = whiten(fig, 135)          # (the back of the page shows through faintly)
            fig.convert("RGB").save(OUT / f"{name}.png", optimize=True)    # RGB: KOReader shows grayscale as a blank box
            print(f"{name}: scan page {pdf}, {fig.width} × {fig.height}")
        table = page_image(z, TABLE_PAGE, tmp)
        table = whiten(table, 150).resize((table.width * 2 // 3, table.height * 2 // 3), Image.LANCZOS)
        table.convert("RGB").save(OUT / "four-forms.jpg", quality=80, optimize=True, progressive=False, subsampling=0)
        print(f"four-forms: scan page {TABLE_PAGE}, {table.width} × {table.height}")


if __name__ == "__main__":
    main()
