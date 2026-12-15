"""Applying stored translations to official content.

Loading is one query per response: everything for one target in one language,
plus the global string set. Applying is exact string replacement — a string that
has a translation is swapped, a string that does not stays exactly as Monash
wrote it.

Nothing in here translates. It looks things up. If the lookup misses, the reader
gets English, and that is the intended outcome rather than a degraded one.
"""
from __future__ import annotations

import re
from collections.abc import Mapping
from datetime import datetime
from typing import Any

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.knowledge.glossary import facts_kept, whole_value
from app.models.translation import (
    CURATED,
    GLOBAL,
    HUMAN,
    MACHINE,
    PUBLISHED,
    ContentTranslation,
)

# The string set applied to every Handbook unit, for the boilerplate the
# Handbook repeats verbatim across thousands of them.
HANDBOOK_GLOBAL = "handbook"


class Translation:
    """Everything stored for one target in one language, ready to apply."""

    __slots__ = (
        "fields", "human_fields", "human_strings", "locale", "machine", "reviewed",
        "source_hash", "stale", "strings", "updated",
    )

    def __init__(self, locale: str) -> None:
        self.locale = locale
        self.fields: dict[str, str] = {}
        self.strings: dict[str, str] = {}
        # Which of those a person wrote. Needed because a machine translation
        # of a whole field would otherwise hide a hand-written paragraph
        # inside it - see ``field``.
        self.human_strings: set[str] = set()
        # Whole fields a person wrote. A guide's title is one: 退出所修课程
        # for "Discontinue your course". The same English sentence also sits in
        # the body's string map, translated there as 退课 - "drop a unit",
        # which is a different and much smaller thing - and the paragraph rule
        # below let that win over the title somebody had written on purpose.
        self.human_fields: set[str] = set()
        self.source_hash: str | None = None
        # True when the source has changed since the translation was written.
        self.stale = False
        # Where the words came from. Both can be true: a page can have a
        # machine body with a few paragraphs corrected by hand.
        self.machine = False
        self.reviewed = False
        # When this target's own rows last changed. The page's English can stay
        # the same for weeks while its translation grows, and anything that
        # keeps a copy of the page (the WeChat bot's index) has to know.
        self.updated: datetime | None = None

    def __bool__(self) -> bool:
        return bool(self.fields or self.strings)

    def field(self, name: str, source: str | None) -> str | None:
        """The translation of a whole field, or the source unchanged.

        A field with no whole-field translation is tried paragraph by
        paragraph. That is what makes the Handbook's boilerplate tractable: a
        unit's teaching approach is two or three stock paragraphs plus, at most,
        one written for that unit, and translating the stock ones once covers
        thousands of units without anybody claiming to have translated the rest.
        """
        if source is None:
            return None
        if name in self.human_fields:
            return self.fields[name]

        paragraphs = source.split("\n\n")
        # A hand-written paragraph beats a machine translation of the whole
        # field that contains it. Without this, the machine's rendering of
        # ENG1090's entire assessment summary matched first and hid the
        # sentence about hurdles that had been written out by hand - the
        # paragraph map was never even consulted.
        if any(part.strip() in self.human_strings for part in paragraphs):
            return "\n\n".join(self.strings.get(part.strip(), part) for part in paragraphs)

        whole = self.fields.get(name) or self.strings.get(source.strip())
        if whole:
            return whole
        if not self.strings or len(paragraphs) == 1:
            return source
        return "\n\n".join(self.strings.get(part.strip(), part) for part in paragraphs)

    def string(self, source: str | None) -> str | None:
        if source is None:
            return None
        return self.strings.get(source.strip()) or source

    def value(self, source: str | None) -> str | None:
        """A Handbook field drawn from a closed list: a campus, a faculty, a level.

        The glossary's agreed wording wins over a machine row. The stored row
        was written once and is primed back into every later pass, so a name
        added to the glossary afterwards would otherwise never reach a unit that
        was already translated. Only a person's (or curated) wording beats it.

        Not for page text: "Malaysia" in a fee table is the country, and
        "Credit" in a sentence is not the grade. Those go through ``string``.
        """
        if source is None:
            return None
        key = source.strip()
        if key in self.human_strings:
            return self.strings[key]
        agreed = whole_value(key, self.locale) if self.locale else None
        return agreed or self.strings.get(key) or source

    def meta(self) -> dict[str, Any] | None:
        """What the UI needs to label this as a translation rather than a source."""
        if not self:
            return None
        return {
            "locale": self.locale,
            "stale": self.stale,
            "unofficial": True,
            "machine": self.machine,
            "reviewed": self.reviewed,
            "updated": self.updated.isoformat() if self.updated else None,
        }


def load(
    db: Session,
    locale: str | None,
    target_type: str,
    target_key: str,
    *,
    source_hash: str | None = None,
    global_key: str | None = HANDBOOK_GLOBAL,
) -> Translation:
    """Every published translation for one target, merged with the global set."""
    return load_many(
        db, locale, target_type, [target_key],
        source_hashes={target_key: source_hash} if source_hash else None,
        global_key=global_key,
    )[target_key]


def load_many(
    db: Session,
    locale: str | None,
    target_type: str,
    target_keys: list[str],
    *,
    source_hashes: Mapping[str, str | None] | None = None,
    global_key: str | None = HANDBOOK_GLOBAL,
) -> dict[str, Translation]:
    """Translations for several targets in one query.

    The guides index renders fifty pages, and fifty round trips to fetch fifty
    titles is how a list page becomes the slowest thing on the site.

    ``source_hashes`` carries the current hash of each English source. When a
    stored row was written against a different one, the translation is still
    returned - a slightly out of date Chinese paragraph beside a "this may be
    out of date" warning is more use than nothing - but it is flagged.
    """
    result = {key: Translation(locale or "") for key in target_keys}
    if not locale or locale == "en" or not target_keys:
        return result

    conditions = [
        (ContentTranslation.target_type == target_type)
        & ContentTranslation.target_key.in_(target_keys)
    ]
    if global_key:
        conditions.append(
            (ContentTranslation.target_type == GLOBAL)
            & (ContentTranslation.target_key == global_key)
        )

    rows = db.scalars(
        select(ContentTranslation).where(
            ContentTranslation.locale == locale,
            ContentTranslation.status == PUBLISHED,
            or_(*conditions),
        )
    ).all()

    # Whatever is applied last wins, so the order is: machine first, then human,
    # and within each of those the shared boilerplate before a page's own rows.
    #
    # Both halves matter, and only one of them used to. Applying every global
    # row before every own row let a *machine* unit string overwrite a *human*
    # boilerplate sentence - which is how ENG1090 kept telling readers 最大分数
    # 为课程45 after that exact paragraph had been written out by hand. A
    # sentence somebody checked must not be replaced by one nobody did, whether
    # it was written for this page or for the thousand pages that share it.
    def order(row: ContentTranslation) -> tuple[int, int]:
        # Machine, then curated wording, then a person's - each beats the last.
        rank = {MACHINE: 0, CURATED: 1, HUMAN: 2}.get(row.provenance, 0)
        return (rank, 0 if row.target_type == GLOBAL else 1)

    shared = [r for r in rows if r.target_type == GLOBAL]

    for key, translation in result.items():
        mine = [r for r in rows if r.target_type != GLOBAL and r.target_key == key]
        for row in sorted(shared + mine, key=order):
            if row.target_type == GLOBAL:
                _apply(translation, row)
                continue
            _apply(translation, row)
            if row.updated_at and (
                translation.updated is None or row.updated_at > translation.updated
            ):
                translation.updated = row.updated_at
            translation.source_hash = translation.source_hash or row.source_hash
            current = (source_hashes or {}).get(key)
            # Only a whole-field translation can go quietly out of date: it
            # replaces the field wholesale, so if the English moved the reader
            # is looking at a paragraph that no longer exists. A string map is
            # keyed by the exact English sentence - when that sentence changes
            # the key simply stops matching and the reader gets the new English,
            # which is the honest outcome and not worth a warning banner on
            # every page the extractor has ever touched.
            if (
                row.text is not None
                and current
                and row.source_hash
                and row.source_hash != current
            ):
                translation.stale = True

    return result


# The translator's own prompt scaffolding. A stored "translation" that still
# carries it ("GLOSSARY:\n\nTEXT:\nNext") is the model echoing its instructions,
# so the reader gets the English instead.
_SCAFFOLD = re.compile(r"(?:^|\n)\s*(?:GLOSSARY|TEXT):")


def _is_scaffold(source: str, translated: str) -> bool:
    return bool(_SCAFFOLD.search(translated)) and not _SCAFFOLD.search(source)


# Requirement group headings were first written "B 部分。核心课程", and the
# crawler stored that wording in every course's own translation rows. The
# separator is now a colon, so a stored heading is read with the new one
# instead of waiting for every course to be translated again.
_PART_HEAD = re.compile(r"^((?:[A-Z]|第 \d+) 部分)。(?=\S)")
_PART_SECOND = re.compile(r"(与 [A-Z] 部分)。(?=\S)")


def _part_colon(translated: str) -> str:
    if not _PART_HEAD.match(translated):
        return translated
    return _PART_SECOND.sub(r"\1：", _PART_HEAD.sub(r"\1：", translated))


def _apply(translation: Translation, row: ContentTranslation) -> None:
    # Curated wording is not a checked translation, so it does not set
    # ``reviewed``; to the reader it is still machine work with better words.
    if row.provenance in (MACHINE, CURATED):
        translation.machine = True
    elif row.provenance == HUMAN:
        translation.reviewed = True
    if row.text is not None:
        translation.fields[row.field] = row.text
        if row.provenance == HUMAN:
            translation.human_fields.add(row.field)
        else:
            # A machine row never carries a person's precedence.
            translation.human_fields.discard(row.field)
    for source, translated in ((row.data or {}).get("strings") or {}).items():
        if isinstance(source, str) and isinstance(translated, str):
            if _is_scaffold(source, translated):
                continue
            # A machine string with the money in another currency (每页 1.10 澳元
            # for RM1.10 per page), a broken link, a changed year or the model's
            # apology is read as the English until it is translated again. A
            # person's wording is theirs to get right.
            if row.provenance == MACHINE and not facts_kept(source, translated):
                continue
            translation.strings[source.strip()] = _part_colon(translated)
            # "Wins over a machine rendering of the whole field it sits in" is
            # what this set means, and curated wording earns that too.
            if row.provenance in (HUMAN, CURATED):
                translation.human_strings.add(source.strip())


# --- applying to blocks ---------------------------------------------------

def translate_blocks(blocks: list[dict[str, Any]], tr: Translation) -> list[dict[str, Any]]:
    """A copy of the block list with every known string swapped.

    Spans are joined before lookup and the translation replaces the whole run,
    because a sentence is the unit a person can translate correctly and "all
    grades," on its own is not. Emphasis inside a translated paragraph is
    therefore dropped; the link on a span is kept when the run had exactly one.
    """
    if not tr.strings:
        return blocks

    out = []
    for block in blocks:
        kind = block.get("type")
        if kind == "heading":
            out.append({**block, "text": tr.string(block.get("text")) or block.get("text")})
        elif kind == "paragraph":
            out.append({**block, "spans": _translate_spans(block.get("spans") or [], tr)})
        elif kind == "list":
            out.append({
                **block,
                "items": [_translate_spans(item, tr) for item in block.get("items") or []],
            })
        elif kind == "table":
            out.append({
                **block,
                "caption": tr.string(block.get("caption")) if block.get("caption") else None,
                "columns": [tr.string(c) or c for c in block.get("columns") or []],
                "rows": [[tr.string(c) or c for c in row] for row in block.get("rows") or []],
                **(
                    {"links": [_translate_spans(link, tr) for link in block["links"]]}
                    if block.get("links") else {}
                ),
                **(
                    {"foot": [[tr.string(c) or c for c in row] for row in block["foot"]]}
                    if block.get("foot")
                    else {}
                ),
                **(
                    {"head": [[tr.string(c) or c for c in row] for row in block["head"]]}
                    if block.get("head")
                    else {}
                ),
            })
        else:
            out.append(block)
    return out


# How much of a run its link has to cover before the whole translated run may
# carry it. Measured over the guides: of the 207 runs where a single link sat
# among plain text, 13 covered nine tenths of the run and 149 covered under a
# third - including a 1,767-character paragraph made clickable end to end by a
# link on "University Health Services". A reader who clicks anywhere in a
# paragraph and lands in their mail client is being told the paragraph is a
# link, and it is not.
WHOLE_RUN = 0.9

# Punctuation an anchor may end in and the sentence around it may not.
_EDGE = " :：.。,，;；、-–—"

# Anchors that say nothing about where they go. Monash pages hang most of their
# PDF guides on "click here", and that phrase is never sent for translation on
# its own, so _relinked had nothing to look for and dropped the link. The whole
# printing page lost all ten of its guides that way in Chinese. These are the
# ways each language writes the same words, longest first so "请点击此处" is not
# split at "此处".
_GENERIC_ANCHORS: dict[str, dict[str, tuple[str, ...]]] = {
    "click here": {
        "zh": ("点击此处", "点击这里", "单击此处", "此处", "这里"),
        "ja": ("ここをクリック", "こちらをクリック", "こちら", "ここ"),
        "ko": ("여기를 클릭", "여기를 누르", "여기"),
    },
    "here": {
        "zh": ("此处", "这里"),
        "ja": ("こちら", "ここ"),
        "ko": ("여기",),
    },
    "read more": {
        "zh": ("阅读更多", "了解更多", "更多信息"),
        "ja": ("続きを読む", "詳細はこちら", "詳しくは"),
        "ko": ("자세히 보기", "더 읽기", "자세히"),
    },
}


def _generic_needles(anchor: str, locale: str) -> tuple[str, ...]:
    """The local wording of a "click here" style anchor, or nothing."""
    key = anchor.strip().rstrip(_EDGE).lower()
    return _GENERIC_ANCHORS.get(key, {}).get(locale, ())


def _translate_spans(spans: list[dict[str, Any]], tr: Translation) -> list[dict[str, Any]]:
    joined = "".join(s.get("text", "") for s in spans).strip()
    translated = tr.strings.get(joined)
    if translated is None:
        # No translation for the run as a whole: try each span, so a list item
        # that is one linked phrase still comes through.
        return [{**s, "text": tr.strings.get(s.get("text", "").strip(), s.get("text", ""))}
                for s in spans]

    urls = {s.get("url") for s in spans}
    if len(urls) == 1 and None not in urls:
        # The run was a link from end to end - a linked heading, a "read more".
        return [{"text": translated, "url": spans[0]["url"]}]

    links = [s for s in spans if s.get("url")]
    if len(links) == 1 and len(links[0]["text"].strip()) >= WHOLE_RUN * len(joined):
        # A list item that is a linked phrase with a word or two around it.
        return [{"text": translated, "url": links[0]["url"]}]
    return _relinked(translated, spans, tr)


def _relinked(
    translated: str, spans: list[dict[str, Any]], tr: Translation
) -> list[dict[str, Any]]:
    """Put each link back on the words it was on, not on the whole paragraph.

    The translation is one string, so where the links belong inside it has to be
    found again. What is looked for is the anchor's own text: either its stored
    translation, or - for an address, a code, a name kept in English - the
    English itself. Carrying the link on the whole run instead is how a reader
    got a paragraph that was blue from end to end and opened their mail client
    wherever they clicked in it.

    A bare "click here" has no translation of its own, so its usual wording in
    the target language is tried last.

    A link whose anchor cannot be found is dropped rather than guessed at. The
    sentence still reads; a link on the wrong words does not.
    """
    out: list[dict[str, Any]] = []
    rest = translated
    for span in spans:
        url = span.get("url")
        anchor = span.get("text", "").strip()
        if not url or not anchor:
            continue
        candidates = (tr.strings.get(anchor), anchor, *_generic_needles(anchor, tr.locale))
        for candidate in candidates:
            needle = (candidate or "").strip()
            if needle and needle not in rest:
                # The anchor often ends in punctuation the translation writes
                # the other way round: "servicedesk@monash.edu:" against
                # ……servicedesk@monash.edu：.
                needle = needle.rstrip(_EDGE)
            if not needle or needle not in rest:
                continue
            before, _, rest = rest.partition(needle)
            if before:
                out.append({"text": before})
            out.append({"text": needle, "url": url})
            break
    if rest:
        out.append({"text": rest})
    return out or [{"text": translated}]


def translated_headings(blocks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Rebuild the outline from already-translated blocks, so the two agree."""
    return [
        {"level": b["level"], "text": b["text"], "id": b["id"]}
        for b in blocks
        if b.get("type") == "heading"
    ]
