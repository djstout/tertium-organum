# Plan: Tertium Organum — Anamnesis Edition

Folder: `~/Projects/Anamnesis Editions/Ouspensky - Tertium Organum (1922)`. Modelled on An Experiment with Time, which is modelled on Stout & Allied Families.

## Decisions
- Edition: the 1922 second American edition (New York: Alfred A. Knopf), "authorized and revised": the 1920
  Manas Press translation by Nicholas Bessaraboff and Claude Bragdon, with Ouspensky's own revisions and his preface
  to the second edition (Constantinople, 1921). The scan is the April 1923 second printing of it.
- The 1920 Manas Press text (Internet Archive `tertiumorganumth00uspe`) is used only to settle doubtful readings.
- Repo: the same GitHub account (djstout), private for now, in the same style.

## Why do it: the existing editions
- Free: sacred-texts.com transcribed the 1922 text (2005); Global Grey's free EPUB is built from such a transcription.
  Its text reads well, but it leaves out the fold-out Table of the Four Forms of the Manifestation of Consciousness
  (the book's summing-up, which the text refers to), has no page numbers, gathers the footnotes at the end, and keeps
  some line-end hyphens ("des-paired", "de-fine").
- Not on Project Gutenberg, Standard Ebooks or Wikisource. Paid EPUBs not inspected.

## 1. Sources and rights
- Scan: Internet Archive `tertiumorganumth0000pdou_o0p8` (in `original/`, with the Archive's OCR and hOCR).
  362 leaves; printed pages run to p. 336 with no gaps (scan page = printed page + 20), then the fold-out table.
- Front matter: half-title, Bragdon's list of books, title, copyright, epigraphs, contents (vii–xi), author's preface
  to the second edition (xiii–), the translators' introduction (1–7).
- Rights: published 1922, so public domain in the US. Ouspensky died 1947 and Bragdon 1946, but Bessaraboff
  (1894–1973; VIAF and Encyclopedia.com) lived until 1973, so the translation stays in copyright in the UK and EU
  until the end of 2043. The README says "public domain in the US", as Project Gutenberg does for such books.
- Leave out later translations (Bragdon's revised 1923 Kegan Paul text, if it differs; E. Kadloubovsky's).

## 2. Layout (as in An Experiment with Time)
- `original/`: scan PDF, IA OCR and hOCR, the ScanRead.AI OCR with `<!-- Page N -->` markers, page images (gitignored).
- `scripts/`: build_epub.py with PROOFREADING, check_epub.py, build_pdf.py, read_scan.py, find_ocr_errors.py,
  read_slant.py and find_italics.py, find_small_print.py, crop_figures.py; `scripts/tools/` (Vision helpers).
- `proofreading/`: worklist.md, book-errors.md, italics.md, small-print.md, readings/; `docs/`; `build/`; README.md.

## 3. Text
- The user runs the scan through ScanRead.AI. Compare it word by word with the IA OCR and Apple Vision.
- Chapter summaries (the italic argument lists under each chapter heading) set as a summary block, as in the book.
- Epigraphs (chapter mottoes such as "Learn to discern the real from the false"), with their sources.
- Footnotes: many, some by the translators; keep each on its page and link both ways.
- Italics and small print: the Dunne tools. Small capitals and spaced emphasis checked by eye.
- Logic and mathematics: "A is A", "A is not Not-A", x = y, the Russian and Sanskrit terms: check by hand.

## 4. Figures and tables
- Figs. 1 and 2 (p. 70, scan 90): crop from the full-resolution page images.
- The small table on p. 327 (Forms / Living world / Man / Higher consciousness): an HTML table.
- The fold-out Table of the Four Forms (scan 357): 4 forms × 10 columns, legible at full resolution. Set it as an HTML
  table (one table per form on a phone, a full grid in the PDF), and include the scan of the fold-out as an image.
- Van Manen's drawing of a four-dimensional sphere (p. 133, scan 153) is reproduced, without a caption: crop it
  too.

## 5. Reader aids
- Linked contents with the chapter summaries; page markers with the printed numbers (roman and arabic) and a page list.
- There is no index in the book: none is added.
- A short note on the text: edition, translators, what was corrected, and the rights note.

## 6. Outputs
- EPUB (EPUBCheck clean) and a 6 × 9 PDF; a cover in the same style as the others; GitHub releases.
