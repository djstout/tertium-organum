<p align="center">
  <img src="artwork/cover.jpg" alt="Cover of the Anamnesis Edition: Tertium Organum, by P. D. Ouspensky, 1922" width="260">
</p>

<h1 align="center">Tertium Organum</h1>

<p align="center">
  <em>by P. D. Ouspensky, translated by Nicholas Bessaraboff and Claude Bragdon<br>
  second American edition (New York: Alfred A. Knopf, 1922)</em><br>
  An Anamnesis Edition for phones, e-readers and print
</p>

<p align="center">
  <a href="https://github.com/djstout/tertium-organum/releases/latest/download/Tertium.Organum.epub"><b>Anamnesis Edition EPUB</b></a> ·
  <a href="https://github.com/djstout/tertium-organum/releases/latest/download/Tertium.Organum.pdf"><b>Anamnesis Edition PDF</b></a> ·
  <a href="https://github.com/djstout/tertium-organum/releases/latest/download/Tertium.Organum.mobi"><b>Kindle MOBI</b></a><br>
  <a href="https://archive.org/download/tertiumorganumth0000pdou_o0p8/tertiumorganumth0000pdou_o0p8.pdf">Original book (PDF)</a> ·
  <a href="https://github.com/djstout/tertium-organum/releases">All releases</a>
</p>

---

*Tertium Organum: The Third Canon of Thought, a Key to the Enigmas of the World* is P. D. Ouspensky's book on the
fourth dimension, on the limits of logic and of the senses, and on "cosmic consciousness". First published in Russia in 1912
and translated into English in 1920, it found readers from architects and painters to mystics. This edition rebuilds
the 1922 second American edition from a scan, so you can read it comfortably on a phone or e-reader, or print it.

## Downloads

### The Anamnesis Edition

| File | Description |
|---|---|
| [**EPUB**](https://github.com/djstout/tertium-organum/releases/latest/download/Tertium.Organum.epub) | For a phone, tablet or e-reader: Apple Books, KOReader, Kobo, Moon+ Reader, ReadEra, Thorium and others. This is the edition at its best: footnotes pop up, and the contents, figures and the Table of the Four Forms are a tap away. |
| [**PDF**](https://github.com/djstout/tertium-organum/releases/latest/download/Tertium.Organum.pdf) | For a computer, or for printing: 394 pages at 6 × 9 inches, with every link working. |
| [**MOBI**](https://github.com/djstout/tertium-organum/releases/latest/download/Tertium.Organum.mobi) | For a Kindle: its web browser downloads this file straight to the Kindle (a Kindle's browser will not download an EPUB). It reads like the EPUB, with the same links and notes. |

### The original book

| File | Description |
|---|---|
| [**PDF**](https://archive.org/download/tertiumorganumth0000pdou_o0p8/tertiumorganumth0000pdou_o0p8.pdf) | The 1922 edition as scanned, page by page, fold-out table included. Use it to check anything in this edition. |

It comes from the [Internet Archive's copy](https://archive.org/details/tertiumorganumth0000pdou_o0p8), the April 1923
second printing. The scan, and the AI OCR text this edition is built from (made with ScanRead.AI), are in
[`original/`](original/).

## Why this edition

The 1922 Knopf edition is the translation "authorized and revised": Ouspensky's own corrections to the second Russian
edition (his preface to it, dated Constantinople 1921, is here), and the translators' revisions of their 1920
Manas Press text, with Bragdon's introduction. Later translations are not used.

Free e-books of *Tertium Organum* exist, but the ones we found are plain text (the best, sacred-texts.com's
transcription of this same 1922 edition, was used here to check this one): no page numbers to cite, footnotes
gathered at the end, and the Table of the Four Forms, a fold-out sheet in the book, lost or flattened.

## What the edition adds

- **The book's structure.** The 23 chapters, each with its summary, the author's preface, the translators'
  introduction and the conclusion, each a tap away from a linked contents list.
- **The Table of the Four Forms.** The fold-out sheet, set as a table (turned on its side to fit a page), then form
  by form for a phone, with the scan of the original sheet beside it.
- **An index.** The book has none. A new Index of Names and Works lists the people and books it quotes or discusses,
  from Aristotle to *Zarathustra*, each page number a link. The book's own references to its pages and chapters
  ("see p. 70") are links too.
- **The figures.** The book's two figures and Van Manen's drawing of a four-dimensional figure, cropped cleanly from the
  full-resolution scan, each with a description for screen readers.
- **Footnotes that pop up.** All 55, linked both ways, including 30 the OCR missed or ran into the text.
- **The 1922 page numbers.** Each original page is marked, and "go to page" in your reader uses the printed numbers,
  so you can cite the book or check the scan.
- **The book's typography.** Its italics, its small capitals and the long quotations it sets in smaller type, all
  recovered from the scan; the formulas of its "higher logic" ("A is A", "This is this") and other lists set line
  by line, as printed; its verse, and Edward Carpenter's "The Ocean of Sex", line by line and stanza by stanza;
  its towers of infinities (∞<sup>∞<sup>∞</sup></sup>).
- **Paragraphs whole.** A paragraph the page break split in two is joined up again, and a footnote that runs on to
  the next page is given whole.
- **A layout that adapts.** Your reader's font, size and day, sepia and dark modes are respected.

## How accurate is it?

The text comes from an AI reading (OCR) of the scan, made with ScanRead.AI. Every word has then been compared with two
independent readings of the same scan, the Internet Archive's OCR and Apple Vision, and every place where both
disagreed with the edition was checked against the scan. Then it was compared with the sacred-texts.com transcription
of the same edition, typed by a person, whose mistakes are not an OCR's: every place where it and one of the readings
disagreed with the edition was checked too, and the other differences were read through.

- The corrections live in `scripts/build_epub.py`: 73 corrections checked against the scan in `PROOFREADING`, among
  them a dozen passages the OCR had silently left out (one of them most of p. 233), and words it had changed into
  commoner ones (*receipts* for Bucke's *recepts*, *millennium* for *millenniums*, *philosopher* for
  *philosophizer*).
- [`proofreading/book-errors.md`](proofreading/book-errors.md) records the book's own misprints (*acount*, *whch*,
  *fom the sun*, a doubled "the the"), 32 of them, and the places checked where the readings disagree. The OCR had corrected most without saying so; this edition keeps them as printed.
- [`proofreading/worklist.md`](proofreading/worklist.md), the word-by-word comparison, is at none, and so is the
  list to check in [`proofreading/retyped.md`](proofreading/retyped.md), the comparison with the transcription.
- The italics were found by measuring the slant of every word on the scan
  ([`proofreading/italics.md`](proofreading/italics.md)), and the small print by the spacing of its lines
  ([`proofreading/small-print.md`](proofreading/small-print.md)). Both lists were checked on samples rather than row
  by row, so an occasional italic may be missing or wrong.

A misreading that all three other readings share can still slip through. Before you quote the book, check the scan: every
page is marked.

### Found a mistake?

[Open an issue](https://github.com/djstout/tertium-organum/issues) with the page number, what the edition says, and
what the scan says. Corrections confirmed against the scan go into the next release.

## Building it yourself

Everything is built from the ScanRead.AI OCR file in `original/`, which is never edited. All corrections live in the
scripts and the lists in `proofreading/`, so every change to the text can be traced.

You'll need Python 3. The EPUB needs nothing else. The PDF needs [WeasyPrint](https://weasyprint.org), and checking
needs [EPUBCheck](https://www.w3.org/publishing/epubcheck/). Remaking the readings of the scan needs macOS (for Apple
Vision), Pillow, OpenJPEG and the scan's page images (see `scripts/read_scan.py`).

```sh
python3 scripts/build_epub.py       # the EPUB, in a few seconds
python3 scripts/check_epub.py       # should report 0 XML errors, 0 broken links and 0 leftovers
python3 scripts/build_pdf.py        # the PDF (brew install weasyprint)
python3 scripts/find_ocr_errors.py  # the proofreading worklist
python3 scripts/compare_retyped.py  # the comparison with the transcription
epubcheck "build/Tertium Organum.epub"   # the official validator (brew install epubcheck)
```

### What's where

```
original/        the 1922 scan, the Internet Archive's OCR, the ScanRead.AI OCR text, as received, and the
                 sacred-texts.com transcription
artwork/         the cover, the 3 figures and the scan of the fold-out table (figures/)
scripts/
  build_epub.py        turns the OCR into the EPUB: every correction is here
  build_pdf.py         typesets the EPUB as a PDF
  check_epub.py        checks a build and counts known problems
  find_ocr_errors.py   the proofreading worklist: the edition against two other readings of the scan
  compare_retyped.py   the edition against the sacred-texts.com transcription
  read_scan.py         those two readings (the Internet Archive's OCR and Apple Vision)
  read_slant.py        measures how much every word on the scan leans
  find_italics.py      turns that into the list of italics
  find_small_print.py  the paragraphs in smaller type
  crop_figures.py      crops the figures and the fold-out table from the scan
  make_release.py      builds, checks and publishes a GitHub release
  tools/               the Apple Vision helpers the scripts compile
proofreading/    the worklist, the comparison with the transcription, the book's own mistakes, the Table of the Four Forms as checked, the italics and
                 small-print lists, and the scan readings
docs/            the plan
build/           the EPUB (the PDF is attached to releases instead)
```

## Copyright and sources

**This edition is in the public domain in the United States only.** The 1922 translation was published in the US
before 1930, so it is free there. Elsewhere it is not yet: Ouspensky died in 1947, but his co-translator Nicholas
Bessaraboff lived until 1973, so in the UK, the EU and other countries that count 70 years from the last translator's
death, the translation stays in copyright until the end of 2043. If you are outside the US, check your own country's
rules before downloading or sharing it.

The scan comes from the [Internet Archive](https://archive.org/details/tertiumorganumth0000pdou_o0p8). Every printed
page is there, the fold-out Table of the Four Forms included.
