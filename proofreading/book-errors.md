# The book's own mistakes, and the readings checked

Every row was checked against the scan (`original/Tertium Organum (1922, 2nd American ed.) - scan.pdf`).

## Kept as printed

Misprints in the 1923 printing of the 1922 edition. The Anamnesis Edition keeps them: it is a record of the book.
The OCR had corrected most of them without saying so; `MISPRINTS` in `scripts/build_epub.py` puts them back, and
setting `KEEP_MISPRINTS` to `False` there prints the corrected forms instead.

| Page | Printed | Note |
| --- | --- | --- |
| p. 3 | `on acount of the author's` | *account* |
| p. 6 | `mathematicians and theoreticial physicists` | *theoretical* |
| p. 6 | `Quspensky handles these new ideas` | *Ouspensky*, in Bragdon's introduction |
| p. 15 | `but just the the properties` | *the*, twice |
| p. 17 | `of whch Berkeley was a representative` | *which* |
| p. 26 | `which we, in substance, preceive` | *perceive* |
| p. 32 | `wont to visit this monastry` | *monastery* |
| p. 33 | `looks at you in perplexitv` | *perplexity* |
| p. 60 | `the chaacteristic peculiarity` | *characteristic* |
| p. 85 | `in addition to the faculity of feeling` | *faculty* |
| p. 99 | `oppressed and exhausted hm` | *him*, in the footnote |
| p. 101 | `the properties and apearance of a surface` | *appearance* |
| p. 116 | `the psychologicial one` | *psychological* |
| p. 122 | `relations whch are new to us` | *which* |
| p. 131 | `half of the distance fom the sun` | *from* |
| p. 133 | `the greater circle circumbscribing the whole` | *circumscribing* |
| p. 162 | `the theosopnical writer, Mabel Collins` | *theosophical* |
| p. 170 | `a merely neligible part` | *negligible* |
| p. 179 | `aspects of one and and the same thing` | *and*, twice (in italics) |
| p. 201 | `possesses a pychic life` | *psychic* |
| p. 215 | `in comparsion with ours` | *comparison* |
| p. 217 | `"cold reason" or intellecct` | *intellect* |
| p. 219 | `as a sign of insantiy` | *insanity* |
| p. 232 | `The possibilty of the expansion` | *possibility*, in the chapter summary |
| p. 240 | `the consciousness absorbs itelf in the all` | *itself* |
| p. 256 | `engaged in caculating relations` | *calculating* |
| p. 262 | `The absudity of both these propositions` | *absurdity* |
| p. 285 | `Even intellctual contact` | *intellectual* |
| p. 288 | `(Superconciousness, p. 381)` | *Superconsciousness* |
| p. 297 | `one special type of conciousness` | *consciousness* |
| p. 298 | `The Varieties of Religous Experience` | *Religious* |
| p. 280 | `pp. lxxiii and lxxiiv` | in a footnote; *lxxiv* |
| p. 298 | `catches up with his neels` | *heels* |
| p. 301 | `I cannot describe the ecstacy I felt` | *ecstasy*, in Symonds's account |
| p. 322 | `Mable Collins'` | in a footnote; *Mabel* |

The running head of p. 179 reads `THE PHYCHE OF MAN`; the edition has no running heads.

The book's own forms, kept: *millenniums*, *recepts* (Bucke's word, beside *percepts* and *concepts*), *philosophizer*,
*sovereignly*, *forthgoing*, *innocency*, *surprisedly*, *symbolics*, *effervescences*, *preëminently*. The OCR had
changed each into a commoner word.

## Readings checked

Places where both readings of the scan (`proofreading/readings/`) disagree with the edition, or where the
sacred-texts transcription and one reading do (`Retyped:` rows, from `scripts/compare_retyped.py`), and the edition
is right. `scripts/find_ocr_errors.py` does not list them again.

| Reading | Why |
| --- | --- |
| Reading: revelations, p. v | Printed in small capitals, which the readings garble. |
| Reading: x, p. v | *Revelations, x. 6*, in small capitals. |
| Reading: claude, p. 7 | The signature: the readings put the lines in another order. |
| Reading: bragdon, p. 7 | The same. |
| Reading: rochester, p. 7 | The same. |
| Reading: january, p. 7 | The same. |
| Reading: in, p. xiii | *In*, with a drop capital the readings miss. |
| Reading: the, p. 11 | *The*, with a drop capital. |
| Reading: too, p. 32 | Printed *too*. |
| Reading: if, p. 34 | *If*, with a drop capital. |
| Reading: in, p. 80 | *In*, with a drop capital. |
| Reading: the, p. 136 | *The*, with a drop capital. |
| Reading: it, p. 156 | *It*, with a drop capital. |
| Reading: psychic, p. 184 | Printed *psychic*, with a broken *c*. |
| Reading: if, p. 198 | *If*, with a drop capital. |
| Reading: gita, p. 208 | Printed *Gitâ*. |
| Reading: the, p. 213 | *The*, with a drop capital. |
| Reading: ecstasy, p. 239 | Printed *Ecstasy*. |
| Reading: there, p. 243 | *There*, with a drop capital. |
| Reading: possesses, p. 251 | Printed *possesses*, with a broken *s*. |
| Reading: everything, p. 254 | *Everything*, with a drop capital. |
| Reading: lxxiii, p. 280 | Printed *lxxiii*; the readings have *Ixxiii*. |
| Reading: lxxiiv, p. 280 | Printed *lxxiiv*. |
| Reading: laotz, p. 289 | Printed *Lao-Tzŭ*, which the comparison splits at the *ŭ*. |
| Reading: i, p. 304 | Printed *I exulted*. |
| Reading: consciousness, p. 306 | Printed *Consciousness*, in italics. |
| Reading: very, p. 306 | *Very*, with a drop capital. |
| Reading: entirely, p. 307 | Printed *entirely*. |
| Reading: consciousness, p. 320 | Printed *consciousness*, with a broken *o*. |
| Reading: oo, p. 250 | The readings take *∞<sup>∞</sup>* for two words. |
| Reading: win, p. 224 | Printed *win*, with a broken *n*. |
| Reading: pyr, p. 99 | "pyr-amid", split across pp. 99 and 100: the readings have its first half on p. 99, the edition the whole word. |
| Retyped: everywhere, p. 279 | "all things are *everywhere*", in italics, which the transcription and a reading leave out. |
| Retyped: diety, p. 282 | "Geniture of the Diety", as printed in the Boehme quotation. |
| Retyped: selfconsciousness, p. 324 | "moments of *self-consciousness*", in italics, which the transcription and a reading leave out. |
| Retyped: quspensky, p. 6 | Printed *Quspensky*: a misprint, kept (see above). |
