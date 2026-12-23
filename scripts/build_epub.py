#!/usr/bin/env python3
"""Build the Anamnesis Edition EPUB of *Tertium Organum* (P. D. Ouspensky, second American edition, 1922).

    python3 scripts/build_epub.py      # writes build/Tertium Organum.epub

Reads the ScanRead.AI OCR in original/, which is never edited, applies the scan-checked corrections in PROOFREADING,
and packages the text with the figures in artwork/figures/ (cropped from the full-resolution page images).

Page numbers: the OCR's `<!-- Page N -->` markers are pages of the scan PDF. page_label() turns them into the printed
page numbers: no page is missing, so the offset is the same throughout (scan page = printed page + 20).
"""
import html
import re
import sys
import uuid
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OCR = ROOT / "original" / "Tertium Organum (1922, 2nd American ed.) - OCR.md"
FIGURES = ROOT / "artwork" / "figures"
COVER = ROOT / "artwork" / "cover.jpg"
CSS = Path(__file__).resolve().parent / "book.css"
OUT = ROOT / "build" / "Tertium Organum.epub"
FOUR_FORMS = ROOT / "proofreading" / "table-of-four-forms.md"
BOOK_ID = "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, "reader-edition/tertium-organum/1922"))


# ---------------------------------------------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------------------------------------------

ROMAN = ["i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x", "xi", "xii", "xiii", "xiv", "xv", "xvi"]


def page_label(pdf):
    """The printed page number of a scan page."""
    if 5 <= pdf <= 20:
        return ROMAN[pdf - 5]          # pp. i–xvi: half-title to the end of the author's preface
    if 21 <= pdf <= 356:
        return str(pdf - 20)           # pp. 1–336
    return None                        # the library's leaves, and the fold-out table


# Every chapter starts at the top of a page (scan pages).
CHAPTER_STARTS = [
    ("I", 31), ("II", 43), ("III", 54), ("IV", 58), ("V", 72), ("VI", 79), ("VII", 93), ("VIII", 100), ("IX", 118),
    ("X", 132), ("XI", 144), ("XII", 156), ("XIII", 163), ("XIV", 176), ("XV", 186), ("XVI", 196), ("XVII", 218),
    ("XVIII", 233), ("XIX", 252), ("XX", 263), ("XXI", 274), ("XXII", 290), ("XXIII", 326),
]
PREFACE_PAGES = range(17, 21)
INTRODUCTION_PAGES = range(21, 31)       # with the half-title "Tertium Organum" (pp. 9–10) before Chapter I
CONCLUSION_PAGES = range(353, 357)
FOUR_FORMS_PAGE = 357


# ---------------------------------------------------------------------------------------------------------------
# Corrections, checked against the scan: (scan page, OCR text, corrected text). The OCR text must occur exactly
# once on that page.
# ---------------------------------------------------------------------------------------------------------------

VERSE_LINE = "\x0e"       # a line break in a block of lines (formulas, verse), put in by PROOFREADING
VERSE_INDENT = "\x0f"     # a line of such a block set in


def verse(*lines):
    """The OCR's lines of a block set line by line, a paragraph each, and the one paragraph they become. A line that
    starts with a tab is set in, as printed."""
    plain = [l.lstrip("\t") for l in lines]
    return "\n\n".join(plain), f" {VERSE_LINE} ".join(VERSE_INDENT * (l != p) + p for l, p in zip(lines, plain))


PROOFREADING = [
    # Checked where both other readings disagreed with the edition and with each other
    (311, "hear the marry,", "hear the many,"),                         # a broken n
    (319, "recovery from anaesthesia,", "recovery from anæsthesis,"),
    (321, "influence of the anaesthetic,", "influence of the anæsthetic,"),
    (257, "of pænomena or", "of phenomena or"),                         # a speck by the h
    (257, "number of phænomena.", "number of phenomena."),
    # two chapter headings the OCR left out
    (72, "Four-dimensional space. \"Temporal body\"", "## CHAPTER V\n\nFour-dimensional space. \"Temporal body\""),
    (252, "The intellectual method, objective knowledge.", "## CHAPTER XIX\n\nThe intellectual method, objective knowledge."),
    # chapter summaries whose first word the OCR clipped
    (144, "ce and the problem of the fourth dimension", "Science and the problem of the fourth dimension"),
    (290, "osophy of Max Müller", "Theosophy of Max Müller"),
    # p. 11: the epigraph's source is "H. P. B."; the OCR read the initials twice
    (31, "H P R\n\n", ""),
    # p. 250: towers of powers of infinity, which the OCR read as rows of ∞ (∞^∞^∞ is printed as three ∞, each
    # smaller and higher than the one before)
    (270, "$\\infty^{\\infty\\infty}$", "$\\infty^{\\infty^{\\infty}}$"),
    (270, "$ \\infty\\infty\\infty\\infty $", "$\\infty^{\\infty^{\\infty}}$"),
    (270, "$ \\infty\\infty $", "$\\infty^{\\infty}$"),
    # p. 133: Van Manen's drawing, which the book prints without a caption, beside the paragraph that begins "I forego"
    # (the OCR put it at the foot of the page): it is moved up, to float beside that paragraph
    (153, '<div style="text-align: center;"><img src="https://files.linnk.ai/translated/43b805b1-535d-408f-9e82-a3a1d6cfb47f/images/a51fd462_img_in_image_box_533_837_738_1036.jpg" alt="Image" width="24%" /></div>',
     ""),
    (153, "I forego the attempt", '<div style="text-align: center;">Drawing 3</div>\n\nI forego the attempt'),
    # p. 179: the running head, misprint and all ("Phyche"), which the OCR kept without its page number
    (199, "## THE PHYCHE OF MAN HIS FUNCTION\n", ""),
    # p. 310: the last two lines of the page, which the OCR left out: section I of the quotations from Dr. Bucke
    (330, "several quotations from his book.", "several quotations from his book.\n\n## I\n\n### What is Cosmic Consciousness?"),
    # p. 287: the end of the footnote begun on p. 286, which the OCR ran into the text (the note is in DROPPED_FOOTNOTES)
    (307, "perfect purity of of the Good,” much regretting that he had not known the books before.—P. D. Ouspensky.",
     "perfect purity of"),
    # p. 72: the last line of the page, which the OCR read twice, the second time with a "3" from the margin
    (92, "the world, and to\n\n3 illusion of the two-dimensionality of himself and the world, and to the apprehension",
     "the world, and to the apprehension"),
    # p. 50: lines of a quotation the OCR made paragraphs of, and a letter it lost
    (70, "medium . . . vibrations of this\n\nmedium would tear asunder portions of matter. And involuntarily the con-\n\n"
         "clusion would be drawn that this medium was unlike any ordinar\n\nmatter. . . . These would be very different "
         "properties to reconcile in one\n\nand the same substance.",
     "medium . . . vibrations of this medium would tear asunder portions of matter. And involuntarily the conclusion "
     "would be drawn that this medium was unlike any ordinary matter. . . . These would be very different properties "
     "to reconcile in one and the same substance."),
    # p. 99–100: a long footnote (see CUT too), which the OCR ran into the text (the note is in DROPPED_FOOTNOTES)
    (119, "*In this connection, there have been some interesting observations made upon the blind who are just "
          "beginning to see.", ""),
    (119, "In the magazine Slepetz (The Blind, 1912) there is a description from direct observation of how those born "
          "blind learn to see after the operation which restored their sight.", ""),
    # passages the OCR left out
    (37, "of which Berkeley was a representative.\n\n",
     "of which Berkeley was a representative.\n\nAccording to dogmatic idealism, all the world, all things—i. e., the "
     "true causes of our sensations—do not exist except in our consciousness: they exist only so far as we know them. "
     "The entire world perceived by us is just a reflection of ourselves.\n\n"),
    (37, "the product of a cognizing being.\n\n",
     "the product of a cognizing being.\n\nSo, according to Kant, everything that we find in things is put in them "
     "by ourselves. Independently of ourselves we do not know what the world is like. And our cognition of things has "
     "nothing in common with the things as they are outside of us—that is, in themselves. Furthermore, and most "
     "important, our ignorance of things in themselves does not depend upon our insufficient knowledge, but is due to "
     "the fact that by means of sensuous perception we cannot know the world correctly at all. That is\n\n"),
    (74, "discover the differences existing between them.\n\n",
     "discover the differences existing between them.\n\nHinton, in his book, A New Era of Thought, examines these "
     "differences very attentively. He represents to himself, on a plane, two equal rectangular triangles, cut out of "
     "paper, the right angles of which are placed in opposite directions. These triangles will be\n\n"),
    (86, "come from below and go above.\n\n",
     "come from below and go above.\n\nThe plane being will never notice it.\n\n"),
    (87, "inconceivable category.\n\n",
     "inconceivable category.\n\nWe could see his world just as it is, and not as it seems to him. We could see the "
     "past and the future; could foretell, direct, and even create events.\n\n"),
    (158, "very doubtful, too.\n\n",
     "very doubtful, too.\n\nIn any case we undoubtedly know that we can express neither the phenomena of life nor "
     "psychic phenomena in the formulæ of physical phenomena; and generally speaking we have for them no formulæ at "
     "all.\n\n"),
    (161, "know nothing about them.\n\n",
     "know nothing about them.\n\nWe know a phenomenon just as much and just as far as it is irritation, i. e., to "
     "the extent that it provokes sensation.\n\n"),
    (161, "causes of phenomena.\n\n",
     "causes of phenomena.\n\nWe do know that some combinations of causes, acting through the organism upon our "
     "consciousness, produce the series of sensations which we recognize as a green tree. But we do not know if\n\n"),
    (193, "point of view.\n\n",
     "point of view.\n\nIn this sensing of that which is not, and in the contact through it with the world of the "
     "wondrous, i. e., truly real, consists the principal element of love in human life.\n\n"),
    (253, "experience really limited?\n\n",
     "experience really limited?\n\nDeveloping science, i. e., objective knowledge, is encountering obstacles "
     "everywhere. Science studies phenomena; just as soon as it attempts to discover causes, it is confronted with the "
     "wall of the unknown, and to it unknowable. The question narrows itself down to this: is this unknowable "
     "absolutely unknowable, or is it so only for the methods of our science?\n\nAt the present time the situation is "
     "just this: the number of unknown facts in every region of scientific knowledge is rapidly increasing; and the "
     "unknown threatens to swallow the known—or the accepted as known. One might define the progress of science, "
     "especially latterly, as a very rapid growth of the regions of nescience.\n\nNescience of course existed "
     "before, and not in less degree than at present. But before, it was not so clearly recognized—at that time "
     "science did not know what it does not know. Now it knows this more and more, and more and more knows its "
     "conditionality. A little more, and in every separate branch of science that which it does not know will become "
     "greater than that which it knows.\n\n"),
    (339, "new world which they enter.\n\n",
     "new world which they enter.\n\nLanguage corresponds to the intellect and is therefore capable of expressing it "
     "perfectly and directly; on the other hand, the functions of the moral nature are not connected with language and "
     "are only capable of indirect and imperfect expression by its agency. Perhaps music, which certainly has its "
     "roots in the moral nature, is, as at present existing, the beginning of a language which will tally and express "
     "emotions as words tally and express ideas. . . .\n\nLanguage is the exact tally of the intellect; for every "
     "concept there is a word or words and for every word there is a concept. . . . No word can come into being "
     "except as the expression of a concept, neither can a new concept be formed without the formation (at the same "
     "time) of the new word which is its expression. But as a matter of fact ninety-nine out of every hundred of our "
     "sense impressions and emotions have never been represented in the intellect by concepts and therefore remain "
     "unexpressed and inexpressible except by roundabout description and suggestion.\n\n"),
    (268, "fully correspond to the", "Everything is either A or Not-A.\n\nfully correspond to the"),
    (286, "## A is both A and Not-A,\n\n", "## A is both A and Not-A,\n\nor,\n\n"),
    # p. 198: the chapter's drop capital "I", which the OCR read a second time, two lines down
    (218, "variously.\n\nI We have", "variously.\n\nWe have"),
    # words the OCR changed into other words
    (24, "our cynicism and", "our cynicisms and"),
    (38, "phenomenonization", "phenomenization"),
    (128, "by millennium's of", "by millenniums of"),
    (147, "præminently", "preëminently"),
    (148, "electro-magnetic symbols;", "electro-magnetic symbolics;"),
    (160, "centuries and millennium and", "centuries and millenniums and"),
    (160, "may live millennium,", "may live millenniums,"),
    (186, "is Parvai,", "is Parvati,"),
    (190, "feelings, effervescence,", "feelings, effervescences,"),
    (201, "says such a philosopher,", "says such a philosophizer,"),
    (201, "And such a philosopher", "And such a philosophizer"),
    (247, "forward for millennium,", "forward for millenniums,"),
    (265, "will surprisingly understand", "will surprisedly understand"),
    (305, "and sovereignty limpid", "and sovereignly limpid"),
    (306, "centre forthcoming radii", "centre forthgoing radii"),
    (334, "feeling of innocence;", "feeling of innocency;"),
    (337, "for receipts increases", "for recepts increases"),
    (337, "per-cepts, receipts and", "per-cepts, recepts and"),
    (346, "men millennium's hence", "men millenniums hence"),
    (350, "centuries and millennium,", "centuries and millenniums,"),
    (353, "centuries and millennium,", "centuries and millenniums,"),
    # found in 1.5's checks (find_ocr_errors.py now also counts stretches with more or fewer words)
    (142, "like Buddha-Siddhartha,", "like Buddha-Siddârtha,"),
    # found by comparing with the sacred-texts transcription (compare_retyped.py)
    (92, "to reevaluate all values", "to revaluate all values"),
    (26, "Quspensky handles", "Ouspensky handles"),        # the misprint is put back by MISPRINTS
    (320, "\n\n1 subjoin, Prof. James", "\n\nI subjoin, Prof. James"),   # a damaged I, which all the readings take for 1
    # misprints the OCR kept: corrected here, and put back by MISPRINTS
    (35, "but just the the properties", "but just the properties"),
    (199, "aspects of one and and the", "aspects of one and the"),
    (318, "up with his neels", "up with his heels"),
    # p. 184: the last three lines of the footnote begun on p. 183, which the OCR set as a paragraph of the text
    (203, "previously unknown and even", "previously unknown and even now but little investigated. The psychic life "
     "is connected not with the brain only, but with the entire body, all its organs, all its tissues. The study of the "
     "activity of glands, and of many other things with which science is now concerning itself, shows that the brain is "
     "by no means the only conductor of the psychic activity of man."),
    (204, "\n\nnow but little investigated. The psychic life is connected not with the brain only, but with the entire "
     "body, all its organs, all its tissues. The study of the activity of glands, and of many other things with which "
     "science is now concerning itself, shows that the brain is by no means the only conductor of the psychic activity "
     "of man.", ""),
    (355, "wanted to say—\n\nthat strange man", "wanted to say—that strange man"),
    # blocks of formulas set line by line, as printed
    (113, *verse("A is A.", "A is not Not-A.", "Everything is either A or Not-A.")),
    (113, *verse("That which was A, will be A.", "That which was Not-A, will be Not-A.",
          "Everything was and will be, either A or Not-A.")),
    (115, *verse("This is this.", "That is that.", "This is not that.")),
    (115, *verse("This man is this man.", "That man is that man.", "This man is not that man.")),
    (224, *verse("I wish to eat.", "I read a newspaper.", "I wait for a letter.")),
    (312, *verse("Kill out all sense of separateness.", "Desire only that which is within you.",
                 "Desire only that which is beyond you.", "Desire only that which is unattainable.")),
]

# Passages to take out, from the first text to the second, both included: the rest of the footnote on pp. 99–100
CUT = [
    (119, "This is how a seventeen-year-old youth,", "The cube, sphere and pyr-"),
    (120, "amid, when placed before him", "as to repose."),
]

# Misprints in the book, which the OCR silently corrected. The edition keeps them, as printed (see
# proofreading/book-errors.md); set KEEP_MISPRINTS to False to print the corrected forms instead.
KEEP_MISPRINTS = True
MISPRINTS = [
    (23, "on account of", "on acount of"),
    (26, "and theoretical physicists", "and theoreticial physicists"),
    (37, "of which Berkeley", "of whch Berkeley"),
    (46, "in substance, perceive.", "in substance, preceive."),
    (52, "visit this monastery", "visit this monastry"),
    (53, "you in perplexity,", "you in perplexitv,"),
    (80, "the characteristic peculiarity", "the chaacteristic peculiarity"),
    (105, "addition to the faculty", "addition to the faculity"),
    (121, "properties and appearance", "properties and apearance"),
    (136, "the psychological one.", "the psychologicial one."),
    (142, "relations which are new", "relations whch are new"),
    (151, "distance from the sun", "distance fom the sun"),
    (153, "greater circle circumscribing", "greater circle circumbscribing"),
    (182, "the theosophical writer", "the theosopnical writer"),
    (190, "a merely negligible part", "a merely neligible part"),
    (221, "possesses a psychic life", "possesses a pychic life"),
    (235, "in comparison with ours", "in comparsion with ours"),
    (237, "or intellect over", "or intellecct over"),
    (239, "sign of insanity;", "sign of insantiy;"),
    (252, "The possibility of the expa", "The possibilty of the expa"),
    (260, "absorbs itself in", "absorbs itelf in"),
    (276, "engaged in calculating", "engaged in caculating"),
    (282, "The absurdity of both", "The absudity of both"),
    (305, "Even intellectual contact", "Even intellctual contact"),
    (308, "(Superconsciousness, p. 381)", "(Superconciousness, p. 381)"),
    (317, "special type of consciousness", "special type of conciousness"),
    (318, "Varieties of Religious Experience", "Varieties of Religous Experience"),
    (26, "Ouspensky handles", "Quspensky handles"),
    (35, "but just the properties", "but just the the properties"),
    (199, "aspects of one and the", "aspects of one and and the"),
    (318, "up with his heels", "up with his neels"),
    (321, "describe the ecstasy I felt", "describe the ecstacy I felt"),
]

# Lines the OCR made headings that are not. Running heads ("PHYSICAL AND METAPHYSICAL FACTS 29") are dropped by
# RUNNING_HEAD; these are sentences that introduce a quotation, which are ordinary paragraphs:
HEADING_AS_TEXT = {
    (38, "In A Critique of Pure Reason Kant affirms that:"),
    (96, "3. Parallel lines do not meet"),
    (154, "C. W. Leadbeater on a note to these remarkable pages says:"),
    (187, "And further:"),
    (192, "Voluptuousness: unto all hair-shirted despisers of the body, a string"),
    (302, "Describing \"illuminations\" Boehme writes, in one of his books:"),
    (314, "Mysticism penetrates into all religions"),
    (321, "I. S. Symonds, whom Prof. James mentions, tells of an interesting mystical experience with chloroform:"),
}
# and these are formulas and sayings the book sets on lines of their own, centred, often in mid-sentence:
DISPLAY = {
    (265, "This is that"), (265, "This is this."), (265, "That is that."), (265, "This is not that."),
    (284, "John and Peter are both men"), (284, "John and Peter are both Johns and Peters"),
    (267, "A is A."), (267, "(That which was A will be A.)"), (267, "A is not Not-A."),
    (267, "(That which was Not-A will be Not-A.)"), (267, "Everything is either A or Not-A."),
    (267, "Everything will be either A or Not-A."), (268, "Everything is either A or Not-A."),
    (268, "Every magnitude is equal to itself."), (268, "The part is less than the whole."),
    (268, "Two magnitudes, equal separately to a third, are equal to each other, etc."),
    (286, "A is both A and Not-A,"), (286, "or,"), (286, "Everything is both A and Not-A,"), (286, "A is all"),
    (295, "Brahma is true, the world is false"), (295, "The soul is Brahma and is nothing else"),
}
RUNNING_HEAD = re.compile(r"^[A-Z“\"][A-Z ’'\"“”?.,:;-]+ \d{1,3}$")

# Words the OCR hyphenated or joined wrongly. Left: line-end hyphens it kept in mid-line. Right: compounds the book
# always prints with a hyphen (as both other readings show wherever the word falls mid-line), which the OCR joined.
WORD_FIXES = {
    "accom-panied": "accompanied", "con-sciousness": "consciousness", "ex-periences": "experiences",
    "exist-ence": "existence", "experi-ence": "experience", "mes-senger": "messenger", "nou-mena": "noumena",
    "nou-menal": "noumenal", "per-cepts": "percepts", "sem-blance": "semblance", "up-heaval": "upheaval",
    "nothing-ness": "nothingness",
    "electromagnetic": "electro-magnetic", "spacesense": "space-sense", "timesense": "time-sense",
    "physicomechanical": "physico-mechanical", "pseudopersonal": "pseudo-personal",
}
WORD_FIX = re.compile(r"\b(" + "|".join(re.escape(w) for w in WORD_FIXES) + r")\b", re.I)


def fix_word(m):
    w = WORD_FIXES[m.group(1).lower()]
    return w[0].upper() + w[1:] if m.group(1)[0].isupper() else w

# Footnotes the OCR left out, by the scan page where they are printed: [(mark, text)], read from the Apple Vision
# reading of the page and checked against the scan.
DROPPED_FOOTNOTES = {
    119: [("*", "In this connection, there have been some interesting observations made upon the blind who are just "
                "beginning to see.\n\nIn the magazine <i>Slepetz</i> (The Blind, 1912) there is a description from "
                "direct observation of how those born blind <i>learn to see after the operation</i> which restored "
                "their sight.\n\nThis is how a seventeen-year-old youth, who recovered his sight after the removal of "
                "a cataract, describes his impressions. On the third day after the operation he was asked what he saw. "
                "He answered that he saw an enormous field of light and misty objects moving upon it. These objects he "
                "did not discern. Only after four days did he begin to discern them, and after an interval of two "
                "weeks, when his eyes were accustomed to the light, he started to use his sight practically, for the "
                "discernment of objects. He was shown all the colors of the spectrum and he learned to distinguish "
                "them very soon, except yellow and green, which he confused for a long time. The cube, sphere and "
                "pyramid, when placed before him seemed to him like the square, the flat disc, and the triangle. When "
                "the flat disc was put alongside the sphere he distinguished no difference between them. When asked "
                "what impression both kinds of figures produced on him just at first, he said that he noticed at once "
                "the difference between the cube and the sphere, and understood that they were not drawings, but was "
                "unable to deduce from them their relation to the square and to the circle, until he felt in his "
                "finger tips the desire to touch these objects. When he was allowed to take the cube, sphere and "
                "pyramid in his hands he at once identified these solids by the sense of touch, and wondered very much "
                "that he was unable to recognize them by sight. He lacked the perception of space, perspective. All "
                "objects seemed flat to him: though he knew that the nose protrudes, and that the eyes are located in "
                "cavities, the human face seemed flat to him. He was delighted with his recovered vision, but in the "
                "beginning it fatigued him to exercise it: the impressions oppressed and exhausted "
                + ("hm" if KEEP_MISPRINTS else "him") + ". For this reason, though possessing perfect sight, he "
                "sometimes turned to the sense of touch as to repose.")],
    45: [("*", "Italics by P. D. Ouspensky. Transl.")],
    75: [("*", "C. H. Hinton, \"A New Era of Thought,\" p. 44.")],
    103: [("*", "R. M. Bucke. \"Cosmic Consciousness,\" p. 12.")],
    110: [("*", "Generally speaking, we do not observe these actions, because we confuse them with \"rational\" "
                "actions; the principal cause of this confusion is that we call \"rational\" actions conscious—which "
                "they are not.")],
    138: [("*", "\"The Fourth Dimension,\" p. 77.")],
    145: [("*", "A convention of Russian scientists, named in honor of the famous Russian chemist, Prof. "
                "Mendeleeyeff. Transl.")],
    171: [("*", "Theosophical Publishing Co., London, 1912, pp. 96-98.")],
    187: [("*", "A Russian journalist and author. Transl.")],
    192: [("*", "In the first Russian edition of this book, in those sketches which took the place of the present "
                "chapter, among other things I made the attempt to classify love, and to differentiate between "
                "\"love\" (individualized feeling) and \"sexual emotion\" (not individualized and undiscriminating in "
                "its longing for the satisfaction of the purely physical desire). But it seems to me now that this "
                "division, like all similar divisions, is unsatisfactory. The difference is not in facts but in men.\n\n"
                "On earth there are living two entirely different races of men; and the difficulty of making "
                "psychological distinctions depends, in great measure, upon the fact that we endeavor to impose on "
                "all men common characteristics which they do not possess."),
          ("†", "F. Nietzsche: \"Thus spake Zarathustra.\" (Boni and Liveright New York), pp. 195, 196.")],
    # (continued at the foot of p. 179)
    198: [("*", "The expression \"section of the world\" is taken as an indicator of the unreality of the forms of "
                "each section. The world is infinite, and all forms are infinite, but to grasp them with the finite "
                "brain-consciousness, i. e., by consciousness reflected in the brain, we must imagine the infinite "
                "forms as being finite, and these are \"sections of the world.\" The world is one, but the number of "
                "possible sections is infinite. Let us imagine an apple: it is one, but we may imagine an infinite "
                "number of sections in all directions and these sections will differ from one another. If instead of "
                "an apple we take a more complicated body, for instance the body of some animal: then the sections "
                "taken in different directions will be even more unlike one another.")],
    201: [("*", "The incorrectness here is not in the idea itself, but in a literal analogy. The thought itself, "
                "that molecules are worlds and worlds are but molecules, deserves attention and study.")],
    242: [("*", "C. H. Hinton, \"A New Era of Thought,\" pp. 77, 78.")],
    259: [("*", "According to the interpretation of the Southern Hindu school of occultism, the four states of "
                "consciousness are understood in somewhat different order. The most remote from the True, the most "
                "illusory, is the waking state; the second—sleep—is already nearer to the True; the third—<i>deep "
                "sleep</i> without dreams—contact with the True; and the fourth, <i>sâmâdhi</i>, or ecstasy—union "
                "with the True.")],
    260: [("*", "The conceptions of the subjective and of the objective should undergo a change. The usual "
                "terminology will be incorrect for an exact understanding. Everything phenomenal will become "
                "subjective; and the truly objective will be that which under ordinary conditions is regarded as "
                "subjective or non-existent.")],
    278: [("*", "\"The Ancient Wisdom,\" by Annie Besant, Introd. p. 23, Theosophical Publishing Society, London."),
          ("†", "Although it should be remembered that we see only three out of seven colors of the solar spectrum.")],
    291: [("*", "<i>Vedânta is the end of the Vedas</i>, the abridgment and commentaries on the Vedas. <i>P. Ouspensky</i>.")],
    300: [("*", "Abridged quotation from \"Select Works of Plotinus,\" transl. by Thomas Taylor. Bohn's Library, "
                "pp. lxxiii and lxxiiv."),
          ("†", "All the ensuing quotations are from the books of Prof. William James, and of Dr. R. M. Bucke.")],
    301: [("*", "See quotation from Van Manen's book, Chap. xi. p. 125.")],
    # (continued at the foot of p. 287; the OCR ran the continuation into the text, see PROOFREADING)
    306: [("*", "The author of \"Superconsciousness,\" M. V. Lodizhensky, told me that in the summer of 1910 he was "
                "in \"Yasnaya Poliana,\" the residence of L. Tolstoy, and he conversed with him about the mystics and "
                "\"The Love of the Good.\" Tolstoy was at first very skeptical about them, but when Mr. Lodizhensky "
                "read to him the quotation, given here, about the circle, Tolstoy became very enthusiastic, and ran "
                "into another room and got a letter in which a triangle was drawn. It appeared that he had "
                "independently almost grasped the thought of Avva Dorotheus, and had written to some one that God "
                "was the apex of a triangle: men the points within the angles; approaching to one another they "
                "approach to God, approaching God, they do the same toward one another. Several days afterward "
                "Tolstoy rode over to Mr. Lodizhensky's, near Tula, and read different parts of \"The Love of the "
                "Good,\" much regretting that he had not known the books before.—P. D. Ouspensky.")],
    308: [("*", "\"The Ante-Nicene Fathers.\" Buffalo, The Christian Literature Pub. Co., 1885. Vol. II, pp. 463, 464.")],
    309: [("*", "Ibid. p. 493.")],
    314: [("*", "Prof. W. James. \"The Varieties of Religious Experience,\" pp. 400, 401.")],
    333: [("*", "See the comment 2, p. 321.")],
    338: [("*", "See the comment 3, p. 322.")],
    342: [("*", "See p. 292. Quotation from Mable Collins' book.")],
    344: [("*", "Dr. Bucke makes a very important error concerning self-consciousness. In his opinion \"simple "
                "consciousness\" characterizes an animal and \"self-consciousness\" characterizes a man. But as a "
                "matter of fact a prolonged self-consciousness during sensation, feeling or thinking is a very rare "
                "phenomenon in man, usually that which is called self-consciousness is simply thought and it goes "
                "post factum. True self-consciousness exists in man only potentially, and, if it manifests itself, it "
                "does so only by moments. These moments of self-consciousness should not be identified with "
                "prolonged self-consciousness. Prolonged self-consciousness is already \"a new consciousness,\" and "
                "there is the possibility of moments of cosmic consciousness, which in the course of further "
                "development may, in turn, become prolonged.")],
}


# ---------------------------------------------------------------------------------------------------------------
# Reading the OCR
# ---------------------------------------------------------------------------------------------------------------

ITALICS = ROOT / "proofreading" / "italics.md"
SMALL_PRINT = ROOT / "proofreading" / "small-print.md"
SMALL = "\x05"          # marks a paragraph the book sets in smaller type
POEM_LINE = "\x10"      # marks a line of a poem the book sets a line to a paragraph, and the first of a stanza:
STANZA = "\x11"
# such poems, by the scan page and words of their first and last lines, and the lines that begin a new stanza
POEMS = [(194, "To hold in continence", 195, "Do I understand that I also")]
STANZAS = {(194, "Scarcely a figure"), (195, "Ocean of millions")}


def start_key(s):
    """The first letters of a paragraph, for matching it against a list whatever its spacing or hyphens."""
    return re.sub(r"[^a-z0-9]", "", re.sub(r"<[^>]+>", "", s).lower())[:30]


def small_print():
    if not SMALL_PRINT.exists():
        return set()
    return {(int(p), start_key(b)) for p, b in
            re.findall(r"^\| (\d+) \| ([^|]+?) \|$", SMALL_PRINT.read_text(encoding="utf-8"), re.M)}


def apply_italics(pages):
    """Set the phrases listed in proofreading/italics.md (made by find_italics.py) in italics."""
    if not ITALICS.exists():
        return 0
    rows = re.findall(r"^\| (\d+) \| (\d+) \| (.+?) \| (?:keep)? ?\|$", ITALICS.read_text(encoding="utf-8"), re.M)
    # (rows marked `drop` do not match, and so are skipped)
    done = 0
    spans = {}                     # every phrase is found in the text as it was, then all are set at once
    for pdf, n, phrase in rows:
        pdf, n = int(pdf), int(n)
        rx = re.compile(r"(?<!\w)" + r"\s+".join(re.escape(w) for w in phrase.split(" ")) + r"(?!\w)")
        found = list(rx.finditer(pages.get(pdf, "")))
        if len(found) < n:
            sys.exit(f"italics.md: {phrase!r} occurs {len(found)} times on scan page {pdf}, not {n} or more")
        spans.setdefault(pdf, set()).add(found[n - 1].span())
    for pdf, sp in spans.items():
        text, last = pages[pdf], None
        for a, b in sorted(sp, reverse=True):
            if last is not None and b > last:
                continue                                 # overlaps a phrase already set
            text = text[:a] + "<i>" + text[a:b] + "</i>" + text[b:]
            last, done = a, done + 1
        pages[pdf] = text
    paras = re.findall(r"^\| (\d+) \| ([^|]+?) \|$", ITALICS.read_text(encoding="utf-8").split("## Whole paragraphs")[-1], re.M)
    for pdf, begins in paras:
        pdf = int(pdf)
        rx = re.compile(r"(^\s*|\n\s*\n)(" + r"\s+".join(re.escape(w) for w in begins.split()) + r"(?:.|\n(?!\n))*)")
        m = rx.search(pages[pdf])
        if not m:
            sys.exit(f"italics.md: no paragraph on scan page {pdf} begins {begins!r}")
        pages[pdf] = pages[pdf][:m.start(2)] + "<i>" + m.group(2).rstrip() + "</i>" + pages[pdf][m.start(2) + len(m.group(2).rstrip()):]
        done += 1
    return done


def load_pages(italics=True):
    raw = OCR.read_text(encoding="utf-8")
    pages = {int(n): body for n, body in re.findall(r"<!-- Page (\d+) -->\n(.*?)(?=<!-- Page |\Z)", raw, re.S)}
    for pdf, wrong, right in PROOFREADING:
        n = pages[pdf].count(wrong)
        if n != 1:
            sys.exit(f"PROOFREADING: {wrong!r} occurs {n} times on scan page {pdf}, not once")
        pages[pdf] = pages[pdf].replace(wrong, right)
    for pdf, start, end in CUT:
        i = pages[pdf].find(start)
        j = pages[pdf].find(end, i)
        if i < 0 or j < 0 or pages[pdf].count(start) != 1:
            sys.exit(f"CUT: {start!r} … {end!r} not found once on scan page {pdf}")
        pages[pdf] = pages[pdf][:i] + pages[pdf][j + len(end):]
    for pdf, right, printed in MISPRINTS if KEEP_MISPRINTS else []:
        if pages[pdf].count(right) != 1:
            sys.exit(f"MISPRINTS: {right!r} occurs {pages[pdf].count(right)} times on scan page {pdf}, not once")
        pages[pdf] = pages[pdf].replace(right, printed)
    pages = {pdf: MATH.sub(lambda m: math(m.group(1)), t) for pdf, t in pages.items()}
    if italics:
        apply_italics(pages)
    return pages


MATH = re.compile(r"\$\s*(.+?)\s*\$")


def math(tex):
    """The OCR's LaTeX for the book's few formulas: a², ∞, ∞ to the power ∞. Powers become (nested) superscripts."""
    t = tex.replace("\\infty", "∞").replace(" ", "")
    while "^{" in t:
        t = re.sub(r"\^\{([^{}]*)\}", r"<sup>\1</sup>", t)
    t = re.sub(r"\^(.)", r"<sup>\1</sup>", t)
    t = t.replace("=", " = ")
    return re.sub(r"\b([a-z])(?=<sup>)", r"<i>\1</i>", t)          # the letter is in italic: a²


IMG = re.compile(r'<div[^>]*>\s*<img[^>]*>\s*</div>|<img[^>]*>')
CENTRED = re.compile(r'^<div style="text-align: center;">(.*?)</div>$', re.S)
SECTION_BREAK = re.compile(r"^(#+\s*)?(\*\s*){3,}$")
FOOTNOTE = re.compile(r"^([*†‡])\s*(?![*])(.+)", re.S)
SYMBOLS = "*†‡"           # the book's footnote marks, in the order a page uses them
TABLE = re.compile(r"^<table.*</table>$", re.S)
PAGE_NUMBER = re.compile(r"^\d{1,3}$")          # a page number the OCR left in the text
DROPPED_HEADING = re.compile(r"^(TERTIUM ORGANUM|CHAPTER [IVXL]+\.?|AUTHOR[’']?S PREFACE TO THE SECOND EDITION|"
                             r"INTRODUCTION TO THE ENGLISH TRANSLATION|CONCLUSION)$")


def blocks_of(text):
    """Split a page into blocks: ('p', text), ('h', text), ('break', ''), ('fig', n), ('note', text), ('table', html)."""
    out = []
    for b in re.split(r"\n\s*\n", text):
        b = b.strip()
        if not b or b == "---" or PAGE_NUMBER.match(b):
            continue
        b = IMG.sub("", b).strip()
        if not b:
            continue
        if TABLE.match(b):
            out.append(("table", b))
            continue
        m = CENTRED.match(b)
        if m:
            inner = m.group(1).strip()
            f = re.fullmatch(r"(?:Fig\.|Drawing) ([IVX]+|\d+)\.?", inner)
            if f:
                n = f.group(1)
                out.append(("fig", int(n) if n.isdigit() else ROMAN.index(n.lower()) + 1))
            continue                                     # labels from inside a figure
        if SECTION_BREAK.match(b):
            out.append(("break", ""))
            continue
        m = FOOTNOTE.match(b)
        if m:
            out.append(("note", (m.group(1), join_lines(m.group(2)))))
            continue
        if b.startswith("#"):
            level = len(b) - len(b.lstrip("#"))
            out.append(("h3" if level == 3 and "Cosmic" in b else "h", join_lines(b.lstrip("#").strip())))
            continue
        out.append(("p", join_lines(b)))
    return out


# ---------------------------------------------------------------------------------------------------------------
# Words
# ---------------------------------------------------------------------------------------------------------------

VOCAB = set()


def build_vocab(pages):
    for t in pages.values():
        VOCAB.update(w.lower() for w in re.findall(r"[A-Za-z]+(?:-[A-Za-z]+)*", t))


def join_hyphen(left, right):
    """Join a word split at a line or page end: keep the hyphen only where the book uses the hyphenated form."""
    a = re.search(r"([A-Za-z]+)-$", left)
    b = re.match(r"([A-Za-z]+)", right)
    if a and b:
        whole, hyph = (a.group(1) + b.group(1)).lower(), (a.group(1) + "-" + b.group(1)).lower()
        if hyph in VOCAB and whole not in VOCAB:
            return left + right
    return left[:-1] + right


def join_lines(b):
    lines = [l.strip() for l in b.split("\n") if l.strip()]
    s = lines[0] if lines else ""
    for l in lines[1:]:
        s = join_hyphen(s, l) if s.endswith("-") and not s.endswith("--") else s + " " + l
    return s


def double_quotes(s):
    """Curl the straight double quotes of one paragraph. A mark after a space, a dash, a bracket, an italic tag or the
    start opens; one before a space or punctuation closes. The OCR sometimes spaces a mark on both sides
    (`the " images " is`): that one is decided by whether a quotation is open."""
    out, open_, i = [], False, 0
    for m in re.finditer(r' *["“”] *', s):
        before = s[:m.start()]
        after = s[m.end():m.end() + 1]
        spaced_before = m.group().startswith(" ") or not before or before[-1] in "(—[\x04\x01" or before.endswith("<i>")
        spaced_after = m.group().endswith(" ") or not after or after in ".,;:!?)]—\x03" or s[m.end():].startswith("</i>")
        if "“" in m.group() or "”" in m.group():        # curled already: keep it, and count it
            opening = "“" in m.group()
        elif re.search(r"[:;]$", s[:m.start()].rstrip()) and after.isupper():   # enquired : " Did
            opening = True
        elif spaced_before and not spaced_after:
            opening = True
        elif spaced_after and not spaced_before:
            opening = False
        else:
            opening = not open_
        out.append(s[i:m.start()])
        if opening:
            out.append((" " if m.group().startswith(" ") and before else "") + "“")
        else:
            out.append("”" + (" " if m.group().endswith(" ") and after not in ",;:!?)]" else ""))   # ". . ." keeps its space
        open_, i = opening, m.end()
    out.append(s[i:])
    return "".join(out)


def typeset(s):
    """Escape, then set quotation marks, apostrophes, dashes and spacing."""
    s = html.unescape(s)
    s = WORD_FIX.sub(fix_word, s)
    s = flat_italics(s.replace("<i>", "\x01").replace("</i>", "\x02"))
    s = s.replace("<sup>", "\x06").replace("</sup>", "\x07")
    s = html.escape(s, quote=False)
    s = s.replace("\x01", "<i>").replace("\x02", "</i>").replace("\x06", "<sup>").replace("\x07", "</sup>")
    s = re.sub(r"\s+([:;!?])", r"\1", s)                       # "then :" -> "then:"
    s = re.sub(r"\s+,", ",", s)
    s = s.replace("--", "—")
    s = re.sub(r"\s*—\s*", "—", s)
    s = re.sub(r"\.\s?\.\s?\.", ". . .", s)
    s = s.replace("''", '"').replace("‘‘", "“").replace("’’", "”")
    # straight double quotes: opening after a space, a dash, a bracket or the start; closing otherwise
    s = double_quotes(s)
    s = re.sub(r"“\s+", "“", s)
    s = re.sub(r"\s+”", "”", s)
    s = re.sub(r"(^|[\s(—\[“\x04\x01]|<i>)'", lambda m: m.group(1) + "‘", s)
    s = s.replace("'", "’")
    s = re.sub(r"‘\s+", "‘", s)
    s = re.sub(r"\s+’(?=[\s,.;:—”)]|$)", "’", s)
    s = re.sub(r"\s{2,}", " ", s).strip()
    s = re.sub(r"\s*" + VERSE_LINE + r"\s*", "<br/>", s)
    s = s.replace(VERSE_INDENT, '<span class="verse-indent"></span>')
    return re.sub(r"\x03([^\x04]+)\x04", lambda m: pb(m.group(1)), s)


def flat_italics(s):
    """Italics inside italics are just italics."""
    out, depth = [], 0
    for ch in s:
        if ch == "\x01":
            depth += 1
            if depth > 1:
                continue
        elif ch == "\x02":
            depth -= 1
            if depth > 0:
                continue
        out.append(ch)
    return "".join(out)


def small_caps_opening(s):
    """The book sets the first word of a chapter in capitals ("THE most difficult …"): show it in small capitals.
    Several words when they are all in capitals ("THE MEANING OF LIFE—this is …")."""
    m = re.match(r"((?:[A-Z][A-Z’'-]*[\s—]+)*?[A-Z][A-Z’'-]+)(?=[\s,.:;—])", s)
    if m and len(m.group(1)) > 1:
        w = m.group(1)
        return f'<span class="sc">{w[0]}{w[1:].lower()}</span>' + s[m.end():]
    return s


# Words the book prints in full capitals, not small capitals, for emphasis; these stay as they are
FULL_CAPITALS = {"ABC", "THE WHOLE", "WHOLE", "ONE", "ASAT", "SAT", "MASTER", "THE MASTERS", "I SAW"}
# Words that keep a capital letter inside a run of small capitals ("ADAM KADMON is HUMANITY")
SC_PROPER = {"ADAM", "KADMON", "SPHYNX", "GOD", "I", "PAUL", "NIRVANA", "DIVINITY", "KINGDOM", "HEAVEN"}
SC_QUOTED = {"A FULL MAN DOES NOT UNDERSTAND"}     # a run that starts a quoted sentence, after a colon
SC_RUN = re.compile(r"(?<![\w’'&])[A-Z][A-Z’'-]*(?:(?:[ ,;:]+|—)[A-Z][A-Z’'-]*)*(?![\w’'])")


def small_caps_runs(t):
    """The book stresses words by setting them in small capitals ("THESE AXIOMS ARE UNTRUE …"); the OCR gives them
    as capitals. Set each run of two or more capital letters as small capitals, keeping the capital that starts a
    sentence and those of proper names. Single capital letters ("A is A"), Roman numerals and FULL_CAPITALS stay."""
    parts = re.split(r"(<[^>]+>)", t)
    seen = ""
    for k, part in enumerate(parts):
        if part.startswith("<"):
            continue

        def sc(m):
            run = m.group()
            letters = re.sub(r"[^A-Z]", "", run)
            if (len(letters) < 2 or max(len(w) for w in re.findall(r"[A-Z]+", run)) < 2
                    or re.fullmatch(r"[IVXLC]+(?:[—-][IVXLC]+)?", run) or run in FULL_CAPITALS):
                return run
            before = re.sub(r"<[^>]+>", "", seen + part[:m.start()])
            start = (not before.strip() or re.search(r"[.!?][”’\"]?\s*[“‘\"]?$", before)
                     or any(run.startswith(q) for q in SC_QUOTED))
            words = re.split(r"([ ,;:—]+)", run)
            out = []
            for j, w in enumerate(words):
                if j % 2 or not w:
                    out.append(w)
                elif w in SC_PROPER or (j == 0 and start):
                    out.append(w[0] + w[1:].lower())
                else:
                    out.append(w.lower())
            return f'<span class="sc">{"".join(out)}</span>'
        parts[k] = SC_RUN.sub(sc, part)
        seen += part
    # "SELF-ELEMENTS", split at a line end, is one run
    return re.sub(r'(<span class="sc">[^<]*)</span>-<span class="sc">', r"\1-", "".join(parts))


def opens_text(text):
    """The first paragraph of a chapter's text starts with a word in capitals and goes on in lower case
    ("THE most …", "A SERIES of …", "THE MEANING OF LIFE—this …"); the summary and the epigraph before it do not."""
    plain = re.sub(r"\x03[^\x04]*\x04|\x05|</?i>", "", text)
    m = re.match(r"((?:[A-Z][A-Z’'-]*[\s,—-]+)+)[a-z]", plain)
    return bool(m and re.search(r"[A-Z]{2}", m.group(1)))


# ---------------------------------------------------------------------------------------------------------------
# Building the text
# ---------------------------------------------------------------------------------------------------------------

def pb(label):
    return (f'<span class="pb" id="p{label}" epub:type="pagebreak" role="doc-pagebreak" '
            f'aria-label="Page {label}" title="Page {label}"></span>')


def runs_on(prev, text, new_page=False):
    """Does `text` continue the paragraph `prev`? When `prev` stops mid-sentence, or a new page starts in lower case
    (after a page that ends in a semicolon or a dash: "never constant; | it always changes"). A block set line by line
    never does ("or, | This man is this man.")."""
    if VERSE_LINE in text:
        return False
    prev = re.sub(r"\x03[^\x04]*\x04|</?i>|\x05", "", prev).rstrip()
    if not prev or prev.upper() == prev:          # a line in capitals ("THE VOICE OF THE SILENCE")
        return False
    if prev.endswith("-") and not prev.endswith("--"):
        return True
    if new_page and re.match(r"(<i>)?[a-z]", text):
        return True
    return bool(re.search(r"[A-Za-z0-9,]$", prev)) and not re.match(r"\*\s", text)


class Section:
    """One file of the book: paragraphs flow from page to page; page markers go where each printed page starts."""

    def __init__(self, file, title):
        self.file, self.title = file, title
        self.items = []            # [kind, text, marks]
        self.pending = []          # page markers waiting for the next block
        self.notes = []            # footnote texts in the order they are printed
        self.labels = []

    def page(self, label):
        if label:
            self.pending.append(f"\x03{label}\x04")
            self.labels.append(label)

    def flush(self):
        """Page markers of blank pages at the end of the section go after its last paragraph."""
        if self.pending:
            for it in reversed(self.items):
                if it[0] == "p":
                    it[1] += "".join(self.pending)
                    break
            self.pending = []

    def add(self, kind, text, joinable=True):
        marks = "".join(self.pending)
        self.pending = []
        k = len(self.items) - 1
        while k >= 0 and self.items[k][0] == "fig":
            k -= 1
        last = self.items[k] if k >= 0 else None
        if kind == "p" and joinable and last and last[0] == "p" and runs_on(last[1], text.lstrip(SMALL), bool(marks)):
            text = text.lstrip(SMALL)
            if last[1].rstrip().endswith("</i>") and text.startswith("<i>"):
                last[1], text = last[1].rstrip()[:-4], text[3:]      # italics running on across the page
            if last[1].rstrip().endswith("-"):
                left = last[1].rstrip()
                joined = join_hyphen(left, text)
                last[1] = joined[:len(left) - 1] + marks + joined[len(left) - 1:]
            else:
                last[1] = last[1].rstrip() + " " + marks + text
            return
        self.items.append([kind, marks + text if kind not in ("fig", "table") else text,
                           marks if kind in ("fig", "table") else ""])


def build_sections(pages):
    title = Section("title.xhtml", "Title Page")
    for pdf in (5, 6, 7, 8):
        title.page(page_label(pdf))
    epigraphs = Section("epigraphs.xhtml", "Epigraphs")
    contents = Section("contents.xhtml", "Contents")
    preface = Section("preface.xhtml", "Author’s Preface to the Second Edition")
    intro = Section("introduction.xhtml", "Introduction to the English Translation")
    conclusion = Section("conclusion.xhtml", "Conclusion")
    chapters = []
    starts = dict((pdf, roman) for roman, pdf in CHAPTER_STARTS)

    small = small_print()
    current = None
    carry = []                   # page numbers of the half-title before Chapter I (pp. 9–10), which has no text
    in_poem = False
    for pdf in sorted(pages):
        if pdf <= 8 or pdf > 356:
            continue
        if pdf in (9, 10):
            epigraphs.page(page_label(pdf))
            if pdf == 9:
                for kind, text in blocks_of(pages[pdf]):
                    epigraphs.add(kind, text, joinable=False)
            continue
        if 11 <= pdf <= 16:
            contents.page(page_label(pdf))       # the contents are rebuilt from the chapters
            continue
        if pdf in PREFACE_PAGES:
            current = preface
        elif pdf in INTRODUCTION_PAGES:
            current = intro
        elif pdf in starts:
            roman = starts[pdf]
            current = Section(f"ch{len(chapters) + 1:02d}.xhtml", f"Chapter {roman}")
            current.roman = roman
            chapters.append(current)
        elif pdf in CONCLUSION_PAGES:
            current = conclusion
        if pdf in (29, 30):
            carry.append(page_label(pdf))
            continue
        for l in carry:
            current.page(l)
        carry = []
        current.page(page_label(pdf))
        page_notes = [(pdf, sym, t) for sym, t in DROPPED_FOOTNOTES.get(pdf, [])]
        for kind, text in blocks_of(pages[pdf]):
            if kind == "p" and any(pdf == a and start_key(text).startswith(start_key(w)) for a, w, b, z in POEMS):
                in_poem = True
            if in_poem and kind == "p":
                last_line = any(pdf == b and start_key(text).startswith(start_key(z)) for a, w, b, z in POEMS)
                stanza = any(pdf == a and start_key(text).startswith(start_key(w)) for a, w in STANZAS)
                current.add("p", SMALL + POEM_LINE + STANZA * stanza + text, joinable=False)
                in_poem = not last_line
                continue
            if kind in ("h", "p") and DROPPED_HEADING.match(text):
                continue                         # running titles and chapter numbers: the build makes its own
            if kind in ("h", "p") and (not text or RUNNING_HEAD.match(text)):
                continue                         # a running head, with its page number
            plain = re.sub(r"</?i>", "", text) if isinstance(text, str) else text   # the lists ignore italics
            if kind == "h" and (pdf, plain) in HEADING_AS_TEXT:
                kind = "p"
            if (pdf, plain) in DISPLAY:
                kind = "disp"
            if kind == "note":
                page_notes.append((pdf, *text))
                continue
            if kind == "p" and any(start_key(text).startswith(k) for p, k in small if p == pdf):
                text = SMALL + text
            current.add(kind, text, joinable=not (pdf in (19, 27) and len(text) < 40))   # signature lines
        current.notes += sorted(page_notes, key=lambda n: SYMBOLS.index(n[1]))

    for sec in (preface, intro, conclusion, *chapters):
        sec.flush()
    for c in chapters:
        split_opening(c)
    return title, epigraphs, contents, preface, intro, chapters, conclusion


def split_opening(c):
    """A chapter opens with its summary (the argument of the chapter), sometimes an epigraph, then the text."""
    paras = [i for i, it in enumerate(c.items) if it[0] == "p"]
    k = next((i for i in paras if opens_text(c.items[i][1])), None)
    if k is None:
        sys.exit(f"{c.title}: cannot find where the text begins")
    head = c.items[:k]
    summary = [it for it in head if it[0] == "p"]
    if not summary:
        sys.exit(f"{c.title}: no summary")
    # the summary may have been read as several paragraphs (one per line): it is one
    c.summary = summary[0][1]
    rest = summary[1:]
    if rest and not rest[0][1].lstrip("\x03").startswith(("“", '"')) and "“" not in rest[0][1][:3]:
        joined = c.summary
        while rest and not re.sub(r"\x03[^\x04]*\x04", "", rest[0][1]).startswith(("“", '"')):
            joined = join_hyphen(joined, rest[0][1]) if joined.endswith("-") else joined + " " + rest[0][1]
            rest = rest[1:]
        c.summary = joined
    c.epigraph = [it[1] for it in rest]
    c.items = [it for it in head if it[0] not in ("p",)] + c.items[k:]
    c.short = re.split(r"(?<=[.?!])\s", re.sub(r"\x03[^\x04]*\x04|\x05", "", c.summary), maxsplit=1)[0]


# ---------------------------------------------------------------------------------------------------------------
# XHTML
# ---------------------------------------------------------------------------------------------------------------

def page_doc(title, body, extra_head=""):
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en" lang="en">
<head>
  <meta charset="UTF-8"/>
  <title>{html.escape(title)}</title>
  <link rel="stylesheet" type="text/css" href="style.css"/>{extra_head}
</head>
<body>
{body}
</body>
</html>
"""


FIG_ALT = {
    1: "Three parallel slanting lines, numbered 1, 2 and 3, crossed by a horizontal line at the points A, B and C.",
    2: "A spiral passing vertically through a horizontal plane; a dotted circle on the plane marks the path of the "
       "point where the spiral cuts it.",
    3: "Van Manen's four-dimensional globe: a large circle; inside it, tapering horns rise from both sides of a small "
       "globe at the bottom and meet above it, leaving an empty upper circle, like a figure 8 inside a circle.",
}
FIG_CAPTION = {1: "I", 2: "II"}          # the drawing on p. 133 has none
# How each figure is printed: its width as a share of the text width, measured on the scan, and its place. Figs. I
# and II stand side by side under the text; the drawing on p. 133 sits at the right of a paragraph, which runs round it.
FIG_LAYOUT = {1: ("row", 26), 2: ("row", 36), 3: ("float", 30)}


def figure(n, marks):
    cap = (f'<p class="figure-caption"><span class="sc">Fig</span>. {FIG_CAPTION[n]}</p>' if n in FIG_CAPTION else "")
    place, width = FIG_LAYOUT[n]
    return (f'<div class="figure {place}" id="fig{n}" style="width: {width}%">{marks}'
            f'<p class="figure-img"><img src="images/fig{n:02d}.png" alt="{html.escape(FIG_ALT[n])}"/></p>{cap}</div>')


def clean_table(t, marks):
    """A table from the OCR: keep its rows and cells, drop the OCR's inline styles."""
    t = re.sub(r"<(table|tr|td|th)\b[^>]*>", r"<\1>", t)
    t = re.sub(r"<td>(.*?)</td>", lambda m: "<td>" + typeset(m.group(1)) + "</td>", t, flags=re.S)
    return f'<div class="table-wrap">{marks}{t.replace("<table>", "<table class=\"book-table\">")}</div>'


def note_ref_pattern():
    # a footnote marker: an asterisk straight after a word or a punctuation mark
    return re.compile(r"(?:(?<=[\w.,;:!?”’)\]])|(?<=</i>))\s?([*†‡])(?=[\s”’—]|$)")


def render_items(sec, first_word_caps=True, refs=None):
    out = []
    ref = note_ref_pattern()
    refs = [] if refs is None else refs
    first = True
    after_display = False
    for kind, text, marks in sec.items:
        if kind == "fig":
            out.append(figure(text, typeset(marks)))
            continue
        if kind == "table":
            out.append(clean_table(text, typeset(marks)))
            continue
        if kind == "break":
            out.append(f'<p class="scene-break">{typeset(marks)}* * *</p>')
            first = True
            continue
        small_type = SMALL in text
        poem, stanza = POEM_LINE in text, STANZA in text
        t = typeset(text.replace(SMALL, "").replace(POEM_LINE, "").replace(STANZA, ""))

        def mark(m):
            refs.append(m.group(1))
            k = len(refs)
            return (f'<a class="fn-ref" epub:type="noteref" role="doc-noteref" id="ref{k}" '
                    f'href="#note{k}">{m.group(1)}</a>')
        t = ref.sub(mark, t)
        if kind == "h":
            out.append(f'<h2 class="section-heading">{t}</h2>')
            first = True
            continue
        if kind == "h3":
            out.append(f'<h3 class="subheading">{t}</h3>')
            first = True
            continue
        if kind == "disp":                   # set in italics, as printed, but for a word between two formulas
            out.append(f'<p class="display{" roman" if text.strip() == "or," else ""}">{t}</p>')
            after_display = True
            continue
        cont = (after_display and re.match(r"(?:<span[^>]*></span>)*[a-z(]", t)) or text.strip() == "or,"
        after_display = False
        if first and first_word_caps:
            t = after_marks(t, small_caps_opening)
        t = small_caps_runs(t)
        cls = " ".join(c for c, on in (("first", first), ("cont", cont), ("small-print", small_type),
                                       ("verse", "<br/>" in t), ("poem", poem),
                                       ("stanza", stanza)) if on)
        out.append(f'<p class="{cls}">{t}</p>' if cls else f"<p>{t}</p>")
        first = False
    rows = []                              # figures printed side by side go in one row
    for o in out:
        if o.startswith('<div class="figure row"') and rows and rows[-1].startswith('<div class="figure-row">'):
            rows[-1] = rows[-1][:-len("</div>")] + o + "</div>"
        elif o.startswith('<div class="figure row"'):
            rows.append('<div class="figure-row">' + o + "</div>")
        else:
            rows.append(o)
    return rows, len(refs)


def after_marks(t, f):
    """Apply f to a paragraph's text after any page markers it starts with."""
    m = re.match(r"((?:<span class=\"pb\"[^>]*></span>)*)(.*)", t, re.S)
    return m.group(1) + f(m.group(2))


def notes_html(sec, nrefs):
    if len(sec.notes) != nrefs:
        sys.exit(f"{sec.file}: {nrefs} footnote markers but {len(sec.notes)} footnotes")
    if not sec.notes:
        return ""
    asides = []
    for k, (pdf, sym, text) in enumerate(sec.notes, 1):
        paras = [typeset(t) for t in text.split("\n\n")]        # a long note has paragraphs
        paras[0] = f'<a class="fn-back" href="#ref{k}" title="Back to the text">{sym}</a> ' + paras[0]
        paras[-1] += f' <span class="fn-page">(p. {page_label(pdf)})</span>'
        asides.append(f'<aside class="footnote" epub:type="footnote" role="doc-footnote" id="note{k}">'
                      + "".join(f"<p>{t}</p>" for t in paras) + "</aside>")
    return ('<section class="footnotes" epub:type="footnotes" role="doc-endnotes">'
            '<h2 class="footnotes-heading">Footnote' + ("s" if len(asides) > 1 else "") + "</h2>"
            + "\n".join(asides) + "</section>")


def header(kicker, h1, sub=None):
    return ('<div class="chapter-header">'
            + (f'<p class="chapter-kicker">{kicker}</p>' if kicker else "")
            + f"<h1>{h1}</h1>"
            + (f'<p class="chapter-subtitle">{sub}</p>' if sub else "")
            + '<p class="chapter-fleuron" aria-hidden="true">❦</p></div>')


def signed(sec):
    """The preface and the introduction end with a signature, a place and a date: short lines, set right."""
    while sec.items and sec.items[-1][0] == "p" and len(re.sub(r"\x03[^\x04]*\x04", "", sec.items[-1][1])) < 40:
        sec.items[-1][0] = "sig"
        sec.items.insert(0, sec.items.pop())          # collected at the front, reversed back below
    sigs = []
    while sec.items and sec.items[0][0] == "sig":
        sigs.append(sec.items.pop(0))
    # as printed: the name (in capitals) first, set right; then the place and the date
    return sorted(sigs, key=lambda it: not re.sub(r"\x03[^\x04]*\x04", "", it[1]).isupper())


def render_signed(sec):
    sigs = signed(sec)
    body, n = render_items(sec)
    def line(t):
        t = typeset(t)
        # the name, printed in small capitals ("P. OUSPENSKY"); a page marker may follow it
        return re.sub(r"^([A-Z][A-Z. ]+[A-Z])(?=<|$)", lambda m: f'<span class="sc">{m.group(1).title()}</span>', t)
    body.append('<div class="signature">' + "".join(f"<p>{line(t)}</p>" for _, t, _ in sigs) + "</div>")
    return "\n".join(body), n


def title_page(sec):
    marks = typeset("".join(sec.pending))
    return page_doc("Tertium Organum", f"""<div class="title-page" epub:type="titlepage">{marks}
  <p class="edition-tag">1922 · Anamnesis Edition</p>
  <h1 class="book-title">Tertium<br/>Organum</h1>
  <p class="book-subtitle">The Third Canon of Thought<br/>A Key to the Enigmas of the World</p>
  <hr class="ornament-rule"/>
  <p class="book-by">By</p>
  <p class="book-author">P. D. Ouspensky</p>
  <p class="book-author-sub">Translated from the Russian by Nicholas Bessaraboff and Claude Bragdon,
  with an introduction by Claude Bragdon</p>
  <p class="book-author-sub">Second American Edition, Authorized and Revised</p>
  <p class="colophon-small">New York: Alfred A. Knopf · 1922</p>
  <p class="colophon-small">Anamnesis Edition {EDITION} · Prepared by {EDITOR}</p>
  <p class="colophon-note">Copyright, 1920, by Manas Press. Copyright, 1922, by Claude Bragdon.
  Published, September, 1922. Second Printing, April, 1923.</p>
</div>""")


def epigraph_page(sec):
    """Two mottoes, each with its source."""
    mottoes = []                         # [text, [source lines]]
    for kind, text, _ in sec.items:
        t = typeset(text)
        if t.startswith(("“", "<span")) and "“" in t[:400]:
            mottoes.append([t, []])
        elif re.sub(r"</?i>", "", t) not in [re.sub(r"</?i>", "", a) for a in mottoes[-1][1]]:
            # "Paul the Apostle" is printed once; the OCR read it twice
            mottoes[-1][1].append(t)
    trailing = typeset("".join(sec.pending))           # p. vi, blank
    body = "".join(f'<div class="epigraph"><p>{t}</p>' + "".join(f'<p class="epigraph-attr">{a}</p>' for a in src)
                   + "</div>" for t, src in mottoes)
    return page_doc("Epigraphs", f'<div class="epigraph-page" epub:type="epigraph">{body}{trailing}</div>')


def chapter_doc(c, refs_start=0):
    body, n = render_items(c)
    summary = typeset(c.summary.replace(SMALL, ""))
    m = re.match(r"((?:<span class=\"pb\"[^>]*></span>)*)(.*)", summary, re.S)
    head = m.group(1) + header("", f"Chapter {c.roman}") + f'<p class="chapter-summary">{m.group(2)}</p>'
    if c.epigraph:
        lines = [typeset(t) for t in c.epigraph]
        head += ('<div class="epigraph">' + "".join(
            f'<p{"" if l.startswith("“") else " class=\"epigraph-attr\""}>{l}</p>' for l in lines) + "</div>")
    return page_doc(c.title, head + "\n".join(body) + notes_html(c, n)), n


# ---------------------------------------------------------------------------------------------------------------
# The Table of the Four Forms
# ---------------------------------------------------------------------------------------------------------------

def four_forms():
    """The fold-out table, from proofreading/table-of-four-forms.md: one `## heading` per column, one line per form."""
    if not FOUR_FORMS.exists():
        return None
    cols = []
    for block in re.split(r"^## ", FOUR_FORMS.read_text(encoding="utf-8"), flags=re.M)[1:]:
        head, *lines = block.strip().split("\n")
        cells = [re.sub(r"^\d\.\s*", "", l).strip() for l in lines if re.match(r"\d\.", l)]
        cols.append((head.strip(), cells))
    return cols


def cell_html(text):
    """A cell's text, with a line break wherever the sheet starts a new line (`<br>` in the table file)."""
    return "<br/>".join(typeset(part.strip()) for part in text.split("<br>"))


def table_doc(marks):
    cols = four_forms()
    out = [header("", "Table of the Four Forms of the Manifestation of Consciousness")]
    out.append('<p class="readers-note first">In the book this table is a fold-out sheet at the end: a row for each '
               'of the four forms, under ten headings. It is too wide for a page, so here it is turned on its side, '
               'with a row for each heading and a column for each form. The same text follows form by form, '
               'easier to read on a small screen, and then a picture of the sheet as printed.</p>')
    forms = ["First Form", "Second Form", "Third Form", "Fourth Form"]
    short = ["1st Form", "2nd Form", "3rd Form", "4th Form"]
    if cols:
        out.append('<div class="four-forms-wrap"><table class="four-forms">')
        out.append("<thead><tr><th></th>" + "".join(f'<th scope="col">{f}</th>' for f in short) + "</tr></thead><tbody>")
        for head, cells in cols:
            out.append(f'<tr><th scope="row">{typeset(head)}</th>'
                       + "".join(f"<td>{cell_html(c)}</td>" for c in cells) + "</tr>")
        out.append("</tbody></table></div>")
        for i, name in enumerate(forms):
            out.append(f'<h2 class="section-heading" id="form{i + 1}">{name}</h2><dl class="four-forms">')
            for head, cells in cols:
                out.append(f"<dt>{typeset(head)}</dt><dd>{cell_html(cells[i]) if i < len(cells) else ''}</dd>")
            out.append("</dl>")
    if (FIGURES / "four-forms.jpg").exists():
        out.append('<div class="figure" id="four-forms-scan"><p class="figure-img"><img src="images/four-forms.jpg" '
                   'alt="The fold-out sheet of the Table of the Four Forms, as printed: ten columns, four rows."/></p>'
                   '<p class="figure-caption">The fold-out sheet, from the scan.</p></div>')
    return page_doc("Table of the Four Forms", "\n".join(out))


# ---------------------------------------------------------------------------------------------------------------
# Packaging
# ---------------------------------------------------------------------------------------------------------------


# The book's references to its own pages and chapters, which become links: (the text as built, the part that links,
# the page or chapter it points to). References to other books' pages are left alone.
REFERENCES = [
    ("From chapter VIII onward", "chapter VIII", "VIII"),
    ("In Chapter X an attempt", "Chapter X", "X"),
    ("(see p. 70)", "p. 70", "70"),
    ("(See table, p. 327.)", "p. 327", "327"),
    ("See the comment 1, p. 321.", "p. 321", "321"),
    ("See the comment 2, p. 321.", "p. 321", "321"),
    ("See the comment 3, p. 322.", "p. 322", "322"),
    ("See p. 292. Quotation", "p. 292", "292"),
]


def link_references(docs, chapters):
    """Turn the book's references to its own pages and chapters into links; each must be found exactly once."""
    page_file = {pid: f for f, x in docs.items() for pid in re.findall(r'id="p([^"]+)"', x)}
    chapter_file = {c.roman: c.file for c in chapters}
    for text, part, target in REFERENCES:
        href = (f"{chapter_file[target]}" if target in chapter_file else f"{page_file[target]}#p{target}")
        found = [f for f, x in docs.items() if x.count(text) == 1]
        if len(found) != 1 or sum(x.count(text) for x in docs.values()) != 1:
            sys.exit(f"REFERENCES: {text!r} is not in the book exactly once")
        f = found[0]
        docs[f] = docs[f].replace(text, text.replace(part, f'<a class="xref" href="{href}">{part}</a>', 1))


# The Anamnesis Edition's index of the people and books the author quotes or discusses: (heading, the text that
# names it). The book has no index; this one is new. A book's title is in italics.
INDEX = [
    ("Aristotle", r"Aristotle"),
    ("Bacon, Francis", r"Bacon"),
    ("Berkeley, George", r"Berkeley"),
    ("Besant, Annie", r"Besant"),
    ("<i>Bhagavad Gita</i>", r"Bhagavad[ -]Gita"),
    ("Blavatsky, H. P.", r"Blavatsky"),
    ("Blood, Benjamin Paul", r"Blood"),
    ("Boehme, Jacob", r"Boehme"),
    ("Bonola, Roberto", r"Bonola"),
    ("Bragdon, Claude", r"Bragdon"),
    ("Bucke, R. M.", r"Bucke"),
    ("Buddha", r"Buddha"),
    ("Carpenter, Edward", r"Carpenter"),
    ("Chuang-Tzu", r"Chuang-[Tt]zu"),
    ("Clement of Alexandria", r"Clement"),
    ("Collins, Mabel", r"Mabel Collins"),
    ("Copernicus", r"Copernicus"),
    ("<i>Cosmic Consciousness</i> (Bucke)", r"(?<=“)Cosmic Consciousness|(?<=book )Cosmic Consciousness"),
    ("<i>Critique of Pure Reason</i> (Kant)", r"Critique of Pure Reason|Pure Reason"),
    ("Dante", r"Dante"),
    ("Darwin, Charles", r"Darwin"),
    ("Dionysius the Areopagite", r"Dionysius"),
    ("Dorotheus, Abba", r"Dorotheus"),
    ("Dostoyevsky, Fyodor", r"Dostoyevsky"),
    ("<i>Dreams of a Ghost-seer</i> (Kant)", r"Ghost-seer"),
    ("Euclid", r"Euclid"),
    ("Fechner, G. T.", r"Fechner"),
    ("Fichte, J. G.", r"Fichte"),
    ("<i>Fourth Dimension, The</i> (Hinton)", r"(?<=“)The Fourth Dimension|(?<=book )The Fourth Dimension"),
    ("Gauss, C. F.", r"Gauss"),
    ("Goethe", r"Goethe"),
    ("Hegel, G. W. F.", r"Hegel"),
    ("Hinton, C. H.", r"Hinton"),
    ("Homer", r"Homer"),
    ("<i>Idiot, The</i> (Dostoyevsky)", r"The Idiot"),
    ("James, William", r"James"),
    ("Kant, Immanuel", r"Kant"),
    ("<i>Koran</i>", r"Koran"),
    ("Krishna", r"Krishna"),
    ("Lao-Tzu", r"Lao-[Tt]zu"),
    ("Leadbeater, C. W.", r"Leadbeater"),
    ("<i>Light on the Path</i> (Mabel Collins)", r"Light on the Path"),
    ("Lobachevsky, N. I.", r"Lobachevsk\w*"),
    ("<i>Love of the Good, The</i> (the Philokalia)", r"Love of the Good"),
    ("Mach, Ernst", r"Mach"),
    ("Minkowsky, Hermann", r"Minkowsk\w*"),
    ("Mohammed", r"Mohammed"),
    ("<i>New Era of Thought, A</i> (Hinton)", r"Era of Thought"),
    ("Newton, Isaac", r"Newton"),
    ("Nietzsche, Friedrich", r"Nietzsche"),
    ("Nordau, Max", r"Nordau"),
    ("<i>Novum Organum</i> (Bacon)", r"Novum Organum"),
    ("<i>Organon</i> (Aristotle)", r"Organon"),
    ("Parmenides", r"Parmenides"),
    ("Paul, the Apostle", r"Paul(?! Blood)"),
    ("Plato", r"Plato"),
    ("Plotinus", r"Plotinus"),
    ("Pushkin, Alexander", r"Pushkin"),
    ("Riemann, Bernhard", r"Riemann"),
    ("Schopenhauer, Arthur", r"Schopenhauer"),
    ("<i>Secret Doctrine, The</i> (Blavatsky)", r"Secret Doctrine"),
    ("Simeon the New Theologian", r"Simeon"),
    ("Spencer, Herbert", r"Spencer"),
    ("Spinoza, Baruch", r"Spinoza"),
    ("Tolstoy, Leo", r"Tolstoy"),
    ("<i>Upanishads</i>", r"Upanishad\w*"),
    ("Van Manen, Johan", r"Van Manen|Manen"),
    ("<i>Varieties of Religious Experience, The</i> (James)", r"Varieties of Religious Experience"),
    ("<i>Voice of the Silence, The</i> (Blavatsky)", r"Voice of the Silence"),
    ("Whitman, Walt", r"Whitman"),
    ("Wundt, Wilhelm", r"Wundt"),
    ("<i>Zarathustra, Thus Spake</i> (Nietzsche)", r"Zarathustra"),
]
INDEXED = ["preface.xhtml", "introduction.xhtml", *[f"ch{n:02d}.xhtml" for n in range(1, 24)], "conclusion.xhtml"]


def index_doc(docs):
    """The index: for each entry, the pages it is named on, each a link to the page."""
    pats = [(head, re.compile(r"(?<![\w-])(?:" + pat + r")(?![\w])")) for head, pat in INDEX]
    hits = {head: [] for head, _ in INDEX}
    for f in INDEXED:
        x = docs[f]
        notes = re.findall(r'<aside class="footnote".*?</aside>', x, flags=re.S)
        x = re.sub(r'<section class="footnotes".*?</section>', "", x, flags=re.S)
        x = re.sub(r'<div class="chapter-header">.*?</div>', "", x, flags=re.S)
        texts = []
        parts = re.split(r'<span class="pb" id="p([^"]+)"[^>]*></span>', x)
        texts += [(parts[k], parts[k + 1]) for k in range(1, len(parts), 2)]
        for n in notes:
            texts.append((re.search(r'<span class="fn-page">\(p\. ([^)]+)\)</span>', n).group(1), n))
        for label, t in texts:
            plain = html.unescape(re.sub(r"<[^>]+>", "", t))
            for head, pat in pats:
                if pat.search(plain) and (label, f) not in hits[head]:
                    hits[head].append((label, f))
    out = [header("Anamnesis Edition", "Index of Names and Works"),
           '<p class="readers-note first">The book has no index. This one, new in the Anamnesis Edition, lists the '
           'people and books it quotes or discusses. The numbers are the pages of the 1922 edition; each one is a '
           'link to its page.</p>']
    letter = ""
    for head, _ in sorted(INDEX, key=lambda e: re.sub(r"<[^>]+>", "", e[0]).lower()):
        if not hits[head]:
            sys.exit(f"INDEX: {head} is not in the book")
        first = re.sub(r"<[^>]+>", "", head)[0].upper()
        if first != letter:
            letter = first
            out.append(f'<h2 class="idx-letter" id="idx-{letter}">{letter}</h2>')
        def order(hit):
            label = hit[0]
            if label.isdigit():
                return (1, int(label))
            vals = [{"i": 1, "v": 5, "x": 10, "l": 50, "c": 100}[c] for c in label]     # pp. xiv, xv, then 1, 2 …
            return (0, sum(-v if i + 1 < len(vals) and v < vals[i + 1] else v for i, v in enumerate(vals)))
        links = ", ".join(f'<a class="idx-link" href="{f}#p{label}">{label}</a>' for label, f in sorted(hits[head], key=order))
        out.append(f'<p class="idx-entry">{head}, {links}</p>')
    return page_doc("Index of Names and Works", "\n".join(out))


# The Anamnesis Edition: its number (raise it for each release) and who prepared it
EDITION, EDITION_YEAR, EDITOR = "1.7", "2026", "Daniel Stout II"
REPO = "https://github.com/djstout/tertium-organum"


def edition_credit():
    """The section that says which edition this is, who prepared it, and where to find the latest version."""
    return (f'<h2 class="section-heading">This Edition</h2>'
            f'<p class="first">Anamnesis Edition {EDITION}, {EDITION_YEAR}. Prepared by {EDITOR}.</p>'
            f'<p>The latest version, the scan it was made from and the scripts that build it are at '
            f'<a href="{REPO}">{REPO.removeprefix("https://")}</a>, where you can also report a mistake.</p>')


def about_page():
    return page_doc("About This Edition", header("", "About This Edition") + """
<p class="first">This Anamnesis Edition follows the second American edition of <i>Tertium Organum</i>, published by
Alfred A. Knopf in New York in 1922: the 1920 translation by Nicholas Bessaraboff and Claude Bragdon, revised with
the author for this edition (see the <a href="preface.xhtml">Author’s Preface</a>). The copy scanned is the second
printing, of April 1923.</p>
<p>The text was read from the Internet Archive’s scan of the book (<i>tertiumorganumth0000pdou_o0p8</i>) and checked
against two further readings of the same scan, and against the transcription of this edition at sacred-texts.com.
The book’s own misprints are kept as printed. The figures are cropped from the scan’s full-resolution page
images, and the fold-out Table of the Four Forms is set as a table. The book’s italics and small capitals were
found on the scan and are kept. The 1922 page numbers are kept too: your reader’s “go to page” uses them, and the
book’s own references to its pages and chapters are links.</p>
<p>The book has no index. The <a href="index.xhtml">Index of Names and Works</a> is new in this edition.</p>
<p>The book is in the public domain in the United States. One of its translators died in 1973, so elsewhere it may
still be in copyright.</p>""" + edition_credit())


def toc_line(c):
    return f"Chapter {c.roman}: {typeset(c.short)}"


def contents_page(chapters, sec):
    marks = typeset("".join(sec.pending))
    rows = [f'{marks}<h2 class="toc-group">Front Matter</h2><ul class="toc-list">',
            '<li><a href="preface.xhtml">Author’s Preface to the Second Edition</a></li>',
            '<li><a href="introduction.xhtml">Introduction to the English Translation</a></li></ul>',
            '<h2 class="toc-group">Chapters</h2><ul class="toc-list">']
    for c in chapters:
        rows.append(f'<li><a href="{c.file}">Chapter {c.roman}</a> <span class="toc-pg">p. {c.labels[0]}</span>'
                    f'<p class="toc-summary">{typeset(re.sub(chr(3) + "[^" + chr(4) + "]*" + chr(4), "", c.summary.replace(SMALL, "")))}</p></li>')
    rows.append("</ul>")
    rows.append('<h2 class="toc-group">Back Matter</h2><ul class="toc-list">'
                '<li><a href="conclusion.xhtml">Conclusion</a></li>'
                '<li><a href="table.xhtml">Table of the Four Forms of the Manifestation of Consciousness</a></li>'
                '<li><a href="index.xhtml">Index of Names and Works</a></li>'
                '<li><a href="about.xhtml">About This Edition</a></li></ul>')
    return page_doc("Contents", header("Anamnesis Edition", "Contents") + "\n".join(rows))


def nav_doc(chapters, page_targets):
    toc = ['<li><a href="epigraphs.xhtml">Epigraphs</a></li>',
           '<li><a href="preface.xhtml">Author’s Preface to the Second Edition</a></li>',
           '<li><a href="introduction.xhtml">Introduction to the English Translation</a></li>']
    for c in chapters:
        toc.append(f'<li><a href="{c.file}">{toc_line(c)}</a></li>')
    toc += ['<li><a href="conclusion.xhtml">Conclusion</a></li>',
            '<li><a href="table.xhtml">Table of the Four Forms</a></li>',
            '<li><a href="index.xhtml">Index of Names and Works</a></li>',
            '<li><a href="about.xhtml">About This Edition</a></li>']
    plist = "\n".join(f'<li><a href="{f}#p{l}">{l}</a></li>' for l, f in page_targets)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en" lang="en">
<head><meta charset="UTF-8"/><title>Contents</title><link rel="stylesheet" type="text/css" href="style.css"/></head>
<body>
<nav epub:type="toc" id="toc"><h1>Contents</h1><ol>
{chr(10).join(toc)}
</ol></nav>
<nav epub:type="page-list" id="page-list" hidden="hidden"><h1>Pages</h1><ol>
{plist}
</ol></nav>
<nav epub:type="landmarks" id="landmarks" hidden="hidden"><h1>Landmarks</h1><ol>
<li><a epub:type="titlepage" href="title.xhtml">Title Page</a></li>
<li><a epub:type="toc" href="contents.xhtml">Contents</a></li>
<li><a epub:type="bodymatter" href="ch01.xhtml">Chapter I</a></li>
</ol></nav>
</body>
</html>
"""


def opf(files, images, has_cover):
    modified = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    items = ['<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
             '<item id="css" href="style.css" media-type="text/css"/>']
    for f in files:
        items.append(f'<item id="{Path(f).stem}" href="{f}" media-type="application/xhtml+xml"/>')
    for img in images:
        mt = "image/jpeg" if img.endswith(".jpg") else "image/png"
        props = ' properties="cover-image"' if img == "cover.jpg" else ""
        items.append(f'<item id="img-{Path(img).stem}" href="images/{img}" media-type="{mt}"{props}/>')
    spine = "\n".join(f'<itemref idref="{Path(f).stem}"/>' for f in files)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid" xml:lang="en">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier id="bookid">{BOOK_ID}</dc:identifier>
<dc:title>Tertium Organum</dc:title>
<dc:creator>P. D. Ouspensky</dc:creator>
<dc:contributor>Nicholas Bessaraboff</dc:contributor>
<dc:contributor>Claude Bragdon</dc:contributor>
<dc:contributor id="editor">{EDITOR}</dc:contributor>
<meta refines="#editor" property="role" scheme="marc:relators">edt</meta>
<dc:language>en</dc:language>
<dc:date>1922</dc:date>
<dc:publisher>Anamnesis Edition</dc:publisher>
<dc:description>The Third Canon of Thought: A Key to the Enigmas of the World. The second American edition (New York: Alfred A. Knopf, 1922), rebuilt from a scan.</dc:description>
<dc:source>https://archive.org/details/tertiumorganumth0000pdou_o0p8</dc:source>
<meta property="dcterms:modified">{modified}</meta>
<meta property="schema:accessMode">textual</meta>
<meta property="schema:accessMode">visual</meta>
<meta property="schema:accessModeSufficient">textual</meta>
<meta property="schema:accessibilityFeature">structuralNavigation</meta>
<meta property="schema:accessibilityFeature">printPageNumbers</meta>
<meta property="schema:accessibilityFeature">alternativeText</meta>
<meta property="schema:accessibilityFeature">table</meta>
<meta property="schema:accessibilityHazard">none</meta>
<meta property="schema:accessibilitySummary">Headings, linked footnotes, the printed page numbers, a description of every figure, and the fold-out table set as text.</meta>
<meta property="pageBreakSource">Tertium Organum, 2nd American edition, Alfred A. Knopf, 1922</meta>
</metadata>
<manifest>
{chr(10).join(items)}
</manifest>
<spine>
{spine}
</spine>
</package>
"""


def with_dimensions(doc):
    """Give every image its width and height, which KOReader needs to lay out a page before the image loads."""
    def add(m):
        tag = m.group(0)
        src = re.search(r'src="images/([^"]+)"', tag)
        if " width=" in tag or not src:
            return tag
        name = src.group(1)
        with Image.open(COVER if name == "cover.jpg" else FIGURES / name) as im:
            w, h = im.size
        return tag.replace("<img ", f'<img width="{w}" height="{h}" ', 1)
    return re.sub(r"<img [^>]*>", add, doc)


def main():
    pages = load_pages()
    build_vocab(pages)
    title, epigraphs, contents, preface, intro, chapters, conclusion = build_sections(pages)
    sections = [title, epigraphs, contents, preface, intro] + chapters + [conclusion]

    page_targets = []
    for s in sections:
        for l in s.labels:
            page_targets.append((l, s.file))

    docs = {}
    has_cover = COVER.exists()
    if has_cover:
        docs["cover.xhtml"] = page_doc("Cover", '<div class="cover"><img src="images/cover.jpg" alt="Cover"/></div>')
    docs["title.xhtml"] = title_page(title)
    docs["epigraphs.xhtml"] = epigraph_page(epigraphs)
    docs["contents.xhtml"] = contents_page(chapters, contents)

    stats = {"footnotes": 0, "figures": 0}
    body, n = render_signed(preface)
    docs["preface.xhtml"] = page_doc(preface.title, header("", "Author’s Preface to the Second Edition") + body + notes_html(preface, n))
    stats["footnotes"] += n
    body, n = render_signed(intro)
    docs["introduction.xhtml"] = page_doc(intro.title, header("", "Introduction to the English Translation") + body + notes_html(intro, n))
    stats["footnotes"] += n
    for c in chapters:
        docs[c.file], n = chapter_doc(c)
        stats["footnotes"] += n
        stats["figures"] += sum(1 for k, *_ in c.items if k == "fig")
    body, n = render_items(conclusion)
    docs["conclusion.xhtml"] = page_doc(conclusion.title, header("", "Conclusion") + "\n".join(body) + notes_html(conclusion, n))
    stats["footnotes"] += n
    docs["table.xhtml"] = table_doc("")
    docs["about.xhtml"] = about_page()
    link_references(docs, chapters)
    about = docs.pop("about.xhtml")
    docs["index.xhtml"] = index_doc(docs)
    docs["about.xhtml"] = about

    files = list(docs)
    images = (["cover.jpg"] if has_cover else []) + sorted(p.name for p in FIGURES.glob("*") if p.suffix in (".png", ".jpg"))

    OUT.parent.mkdir(exist_ok=True)
    tmp = OUT.with_suffix(".tmp.epub")
    docs = {f: with_dimensions(d) for f, d in docs.items()}
    # page markers that open a document go inside a block: no bare <span> directly in <body> (CREngine)
    docs = {f: re.sub(r'(<body>\s*)((?:<span class="pb"[^>]*></span>\s*)+)', r'\1<div class="pb-group">\2</div>', d)
            for f, d in docs.items()}
    with zipfile.ZipFile(tmp, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", """<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
<rootfiles><rootfile full-path="OEBPS/package.opf" media-type="application/oebps-package+xml"/></rootfiles>
</container>
""", compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/package.opf", opf(files, images, has_cover), compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/nav.xhtml", nav_doc(chapters, page_targets), compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/style.css", CSS.read_text(encoding="utf-8"), compress_type=zipfile.ZIP_DEFLATED)
        for f, d in docs.items():
            z.writestr(f"OEBPS/{f}", d, compress_type=zipfile.ZIP_DEFLATED)
        if has_cover:
            z.write(COVER, "OEBPS/images/cover.jpg", compress_type=zipfile.ZIP_STORED)
        for img in images:
            if img != "cover.jpg":
                z.write(FIGURES / img, f"OEBPS/images/{img}", compress_type=zipfile.ZIP_STORED)
    tmp.replace(OUT)
    print(f"Built {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1e6:.1f} MB): {len(chapters)} chapters, "
          f"{stats['figures']} figures, {stats['footnotes']} footnotes, {len(page_targets)} page markers")


if __name__ == "__main__":
    main()
