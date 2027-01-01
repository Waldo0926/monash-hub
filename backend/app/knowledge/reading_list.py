"""Which lines of a unit's reading list are notes to the student.

A reading list is mostly citations, and a book title is looked up in English, so
those stay as published. The rest is the faculty talking to the student: where
the material is, what to bring, which book is the required one. One entry often
holds both, a citation and the sentence about it, so the choice is made line by
line. The translator and the page use the same rule, so a title that happens to
be translated somewhere else on the site is never swapped in here.
"""
from __future__ import annotations

import re

_NOTE = re.compile(
    r"\b(?:you|your|we|this unit|students?|there (?:is|are|may)|moodle|no required|please"
    r"|is|are|be|will|can|may|must|covers|consists?|varies|requires?|required|available"
    r"|access to|internet access|to be advised|if applicable|following|relevant to|freeware"
    r"|campus licensed|free to)\b",
    re.I,
)
# Things to bring or use, named without a verb: "A laptop with Windows".
_THING = re.compile(
    r"\b(?:laptops?|tablets?|smartphones?|calculators?|lab coats?|laboratory coats?"
    r"|safety glasses|footwear|notebook for|headphones|webcam|lecture (?:notes|slides|handouts)"
    r"|handouts|recorded videos|(?:course|class|laboratory|learning|teaching) materials?"
    r"|practice sessions?|prescribed text(?:s|books?|\(s\))?|prescribed readings?"
    r"|other (?:textbooks|books|readings)|journal articles|peer-reviewed articles"
    r"|software|licence|computer for|platform|BYOD|enclosed shoes|toe shoes|hard[ -]drives?"
    r"|hard disk|memory stick|equipment|textbook subscription|databases|sourced online"
    r"|further information|online learning|recommended reading list|installed in"
    r"|(?:in|on) the (?:computer )?labs?|computer lab|online information|workbook"
    r"|log book|find example|papers assigned)\b",
    re.I,
)
# A year, an edition, an ISBN or a publisher: somebody else's title.
_CITATION = re.compile(
    r"\b(?:1[89]|20)\d\d[a-z]?\b(?!\s*(?:words|points))|\bISBN\b|\bDOI\b"
    r"|\b\d+(?:st|nd|rd|th)?\.? ?(?:ed\b|edn\b|edition\b)"
    r"|\b(?:first|second|third|fourth|fifth|any|global|international|australian) edition\b"
    r"|\bedn?\.|\bet al\b|\bvol\.|\bpp\.|\bchapter \d"
    r"|\b(?:Press|Publish(?:ers|ing)|Pearson|Wiley|McGraw|Cengage|Springer|Elsevier"
    r"|Routledge|Prentice|LexisNexis|Thomson)\b",
    re.I,
)
# About a book rather than the book: these may name an edition.
_ABOUT_A_BOOK = re.compile(
    r"^\W*(?:you may use|please)\b|\bis (?:recommended|prescribed) for the\b", re.I)
_URL = re.compile(r"<?https?://\S+|\bwww\.\S+")
_LOWER = re.compile(r"\b[a-z]{2,}\b")


def is_note(line: str) -> bool:
    words = _URL.sub(" ", line)
    if " " not in words.strip() or not _LOWER.search(words):
        return False
    if _ABOUT_A_BOOK.search(words):
        return True
    if _CITATION.search(words):
        return False
    return bool(_NOTE.search(words) or _THING.search(words))


def notes(entry: str) -> list[str]:
    """The notes in one entry: itself when all of it is one, or its lines."""
    lines = [line.strip() for line in entry.split("\n") if line.strip()]
    found = [line for line in lines if is_note(line)]
    return [entry.strip()] if found and len(found) == len(lines) else found
