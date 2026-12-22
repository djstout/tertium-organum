#!/usr/bin/env python3
"""Compare the edition with the sacred-texts.com transcription, word by word, and write proofreading/retyped.md.

    python3 scripts/compare_retyped.py

The worklist (find_ocr_errors.py) lists a word when both of the scan's other readings, the Internet Archive's OCR and
Apple Vision's, disagree with the edition. A misreading that the OCR shares with one of them is not listed there.
sacred-texts.com scanned and proofread the same 1922 text by hand in 2005, so its mistakes are not an OCR's: where it
differs from the edition, and one of the readings has its word, the edition is probably wrong. Those are the
worklist part of this file, which must be cleared like the worklist: fix the edition in PROOFREADING, or record the
reading in proofreading/book-errors.md as `Retyped: word, p. N`.

The other differences are slips in the transcription, its normalized spellings, and misprints the edition keeps. They
are listed below the worklist part for reading through, not for clearing. Figure captions and note numbers, which
the transcription lacks, are not listed.
"""
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from find_ocr_errors import TABLES, align, edition_pages, page_label, reading, tokens  # noqa: E402

RETYPED = ROOT / "original" / "Tertium Organum (1922) - sacred-texts transcription.txt"
BODY_PAGES = [*range(9, 11), *range(17, 357)]     # as in find_ocr_errors.py: the title pages and contents are rebuilt
READINGS = ("ia", "vision")
FADED_PAGES = set()
OUT = ROOT / "proofreading" / "retyped.md"
SETTLED = ROOT / "proofreading" / "book-errors.md"
LONG = 12          # a run longer than this is a passage one text has and the other lacks


def retyped_tokens():
    """The transcription page by page ("[p. 21]"), each chapter's footnotes ("^21:1 …") put back at the foot of
    their page, as the edition's pages are read."""
    text = RETYPED.read_text(encoding="utf-8")
    notes = {}
    for page, note in re.findall(r"(?m)^\^(\w+):\d+ (.*)$", text):
        notes[page] = notes.get(page, "") + "\n" + note
    text = re.sub(r"(?m)^\^\w+:\d+ .*$|^Footnotes\s*$|^Click to enlarge\s*$", "", text)
    parts = re.split(r"\[p\. (\w+)\]", text)
    out = parts[0]
    for k in range(1, len(parts), 2):
        out += "\n" + parts[k + 1] + notes.get(parts[k], "")
    return tokens(out)


def settled():
    out = set()
    if SETTLED.exists():
        for word, page in re.findall(r"Retyped: `?([^`,|]+?)`?, p\. ([0-9ivx]+)", SETTLED.read_text(encoding="utf-8")):
            out.add((page, " ".join(tokens(word))))
    return out


def main():
    pages = edition_pages()
    ed, where, ga, vi = [], [], [], []           # the edition's words, their page, and the readings' words there
    for pdf in BODY_PAGES:
        label = page_label(pdf)
        if label not in pages:
            continue
        words = tokens(pages[label])
        a, b = (tokens(reading(kind, pdf)) for kind in READINGS)
        ma, ia = align(words, a) if a else ([None] * len(words), {})
        mb, ib = align(words, b) if b else ([None] * len(words), {})
        for i, w in enumerate(words):
            ed.append(w)
            where.append((label, pdf))
            ga.append((ma[i], ia.get(i, [])))
            vi.append((mb[i], ib.get(i, [])))
    rt = retyped_tokens()
    done = settled()

    def readings_have(i1, i2, want):
        """Does either reading of the edition's words i1:i2 give the transcription's words?"""
        for r in (ga, vi):
            got = []
            for i in range(i1, i2):
                got += r[i][1] + ([r[i][0]] if r[i][0] else [])
            if i2 < len(r):
                got += r[i2][1]                   # words the reading has before the next edition word
            if got == want:
                return True
        return False

    def ctx(i, n=5):
        return " ".join(ed[max(0, i - n):i])

    suspect, other, passages = [], [], []
    for op, i1, i2, j1, j2 in SequenceMatcher(None, ed, rt, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        k = min(i1, len(ed) - 1)
        label, pdf = where[k]
        edw, rtw = " ".join(ed[i1:i2]), " ".join(rt[j1:j2])
        if max(i2 - i1, j2 - j1) > LONG:
            passages.append((label, i2 - i1, j2 - j1, ctx(i1), edw[:80], rtw[:80]))
            continue
        if (op == "delete" and all(w.isdigit() or w == "fig" for w in ed[i1:i2])) or (
                op == "replace" and [w.replace("l", "1") for w in ed[i1:i2]] == rt[j1:j2]):
            continue       # captions and note numbers, which it lacks; l. . . (left), which it types as 1
        row = (f"p. {label} (scan {pdf})", edw or "—", rtw or "—",
               f"{ctx(i1)} *{edw or '^'}* {' '.join(ed[i2:i2 + 5])}")        # not bold: a bold number is a count
        if (pdf not in FADED_PAGES and pdf not in TABLES and readings_have(i1, i2, rt[j1:j2])
                and (label, edw) not in done):
            suspect.append(row)
        else:
            other.append(row)

    lines = ["# The edition and the sacred-texts transcription", "",
             "Written by `scripts/compare_retyped.py`: the edition compared word by word with the sacred-texts.com "
             "transcription of the same 1922 text. Check the first list against the scan: fix the edition in "
             "`PROOFREADING` in `scripts/build_epub.py`, or record the edition's word in "
             "`proofreading/book-errors.md` as `Retyped: word, p. N`.", "",
             f"- The transcription and a reading of the scan disagree with the edition: **{len(suspect)}**", "",
             f"## The transcription and a reading of the scan disagree with the edition ({len(suspect)})", ""]
    lines += [f"- {p}: edition `{e}`, transcription `{r}` — {c}" for p, e, r, c in suspect] or ["_None._"]
    lines += ["", f"## Other differences ({len(other)})", "",
              "Slips in the transcription, its spellings, and misprints kept as printed: for reading, not clearing.", ""]
    lines += [f"- {p}: edition `{e}`, transcription `{r}` — {c}" for p, e, r, c in other]
    lines += ["", f"## Longer passages ({len(passages)})", "",
              "Runs of more than a dozen words: the front matter, and passages one text has and the other lacks.", ""]
    lines += [f"- p. {p}: {n} words in the edition, {m} in the transcription, after “{c}”: edition `{e}…`, "
              f"transcription `{r}…`" for p, n, m, c, e, r in passages]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)}: {len(suspect)} to check, {len(other)} other differences, "
          f"{len(passages)} longer passages")


if __name__ == "__main__":
    main()
