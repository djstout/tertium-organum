#!/usr/bin/env python3
"""Find the passages the book sets in smaller type, and write proofreading/small-print.md.

    python3 scripts/find_small_print.py

The book sets its long quotations (Hinton, Bucke, the mystics) in smaller type. The OCR does not say which. Smaller type
sits on closer lines, so this measures, in the Internet Archive's hOCR, the distance from one line to the next as a
share of the width of the text: about 41 per 1,000 in the main text, 34 in the small print and 28 in the footnotes
(a share, not pixels, because the pages were scanned at slightly different scales). A paragraph of two or more lines
counts as small print when its lines are 30 to 37 apart; a one-line paragraph (nothing to measure) counts as small
print when the paragraphs either side of it do. Footnotes are left out: the edition sets them small anyway.

The paragraphs found are matched to the OCR's by aligning the two texts word by word, and listed by scan page and the
words they begin with. The build sets them in a smaller size.
"""
import html
import re
import statistics
import sys
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build_epub  # noqa: E402

HOCR = ROOT / "original" / "Tertium Organum (1922, 2nd American ed.) - Internet Archive hOCR.html"
OUT = ROOT / "proofreading" / "small-print.md"
SMALL = (30.0, 37.5)        # line pitch per 1,000 of the text width
WORD = re.compile(r"[A-Za-z0-9]+")


def hocr_paragraphs():
    """{scan page: [(line pitch per 1,000 of the text width, or None, words)]}"""
    text = HOCR.read_text(encoding="utf-8")
    out = {}
    for pdf, page in enumerate(re.split(r'<div class="ocr_page"', text)[1:]):   # page 0 is a colour card
        pars = []
        for par in re.split(r'class="ocr_par"', page)[1:]:
            lines = []
            for m in re.finditer(r'class="ocr_line"[^>]*bbox (\d+) (\d+) (\d+) (\d+)(.*?)(?=class="ocr_line"|$)', par, re.S):
                words = [html.unescape(w) for w in re.findall(r'class="ocrx_word"[^>]*>([^<]*)<', m.group(5))]
                lines.append((int(m.group(3)) - int(m.group(1)), int(m.group(2)), " ".join(words)))
            pars.append(lines)
        widest = max((w for p in pars for w, _, _ in p), default=0)
        result = []
        for p in pars:
            pitch = [b[1] - a[1] for a, b in zip(p, p[1:])]
            result.append((statistics.median(pitch) / widest * 1000 if pitch and widest else None,
                           " ".join(t for _, _, t in p)))
        out[pdf] = result
    return out


def main():
    pages = build_epub.load_pages(italics=False)
    hocr = hocr_paragraphs()
    # a flat run of paragraphs through the book, so that short ones can follow their neighbours across pages
    flat = [(pdf, d, t) for pdf in sorted(hocr) if 17 <= pdf <= 356 for d, t in hocr[pdf] if t.strip()]
    small = [d is not None and SMALL[0] <= d < SMALL[1] for _, d, _ in flat]
    for i, (_, d, t) in enumerate(flat):
        if d is None and 0 < i < len(flat) - 1 and small[i - 1] and small[i + 1]:
            small[i] = True
    rows = []
    for pdf in sorted({p for p, _, _ in flat}):
        text = pages.get(pdf, "")
        if not text:
            continue
        scan_tok, scan_small = [], []
        for (p, d, t), s in zip(flat, small):
            if p == pdf:
                is_note = t.lstrip(" -|").startswith(("*", "†"))
                for w in WORD.findall(t):
                    scan_tok.append(w.lower())
                    scan_small.append(s and not is_note)
        ocr = [(m.group().lower(), m.start(), m.end()) for m in WORD.finditer(text)]
        flag = [False] * len(ocr)
        for op, i1, i2, j1, j2 in SequenceMatcher(None, [t for t, _, _ in ocr], scan_tok, autojunk=False).get_opcodes():
            if op == "equal" or (op == "replace" and i2 - i1 == j2 - j1):
                for k in range(i2 - i1):
                    flag[i1 + k] = scan_small[j1 + k]
        in_summary = pdf in {p for _, p in build_epub.CHAPTER_STARTS}
        for m in re.finditer(r"[^\n](?:.|\n(?!\n))*", text):
            block = m.group()
            if in_summary:                            # the chapter's summary, which the build sets in its own style
                if block.startswith("#") or not build_epub.opens_text(block):
                    continue
                in_summary = False
            if block.startswith(("<", "#", "* ")) or re.fullmatch(r"[*\s]+", block):
                continue
            inside = [i for i, (_, a, b) in enumerate(ocr) if m.start() <= a and b <= m.end()]
            if inside and sum(flag[i] for i in inside) > 0.6 * len(inside):
                rows.append((pdf, " ".join(block.split()[:8])))
    lines = ["# Small print", "",
             "Written by `scripts/find_small_print.py`: the paragraphs the book sets in smaller type, found by the "
             "number of letters on a line. The build sets them smaller. Delete a wrong row, or add a missed one.", "",
             f"{len(rows)} paragraphs.", "",
             "| scan page | paragraph begins |", "| --- | --- |"]
    lines += [f"| {p} | {b} |" for p, b in rows]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)}: {len(rows)} paragraphs")


if __name__ == "__main__":
    main()
