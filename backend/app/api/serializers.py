"""ORM row -> JSON shapes.

Kept in one place so that "official" and "community" payloads always carry the
fields the UI needs to label them differently: a source, and when we last
checked it.

Official payloads optionally carry a third thing: a ``translation`` object, set
when a human-written translation was applied. The UI needs it to say so on
screen - a Chinese paragraph presented as though Monash wrote it in Chinese is
the one outcome the whole translation feature has to avoid. ``None`` means what
you are reading is the source, verbatim.
"""
from __future__ import annotations

import re
from typing import Any

from app.knowledge.faq_seed import MALAYSIA_PAGES
from app.knowledge.reading_list import is_note, notes
from app.knowledge.translations import Translation, translate_blocks, translated_headings
from app.models.community import CommunityAnswer, CommunityPost
from app.models.curriculum import AreaOfStudy, Course
from app.models.handbook import Unit
from app.models.knowledge import FaqEntry, OfficialPage

# A translation that has nothing in it: every serialiser can take one, so the
# untranslated path is the same code as the translated one.
NO_TRANSLATION = Translation("")


def _iso(value) -> str | None:
    return value.isoformat() if value else None


def requisite_group(group, tr: Translation = NO_TRANSLATION) -> dict[str, Any]:
    """One requisite rule, with the groups nested inside it.

    The nesting carries the meaning: FIT2099 asks for one of six programming
    units *or* an engineering pair, and rendered as a flat list of groups that
    reads as "all of the above".
    """
    return {
        "requisite_type": group.requisite_type,
        "connector": group.connector,
        "title": group.title,
        "description": tr.string(group.description),
        "items": [
            {
                "code": i.item_code,
                # The Handbook's own wording, translated - not the unit's
                # current title. A requisite record is a snapshot: FIT2102
                # names FIT1008 as "Introduction to computer science", which
                # is what it was called in 2019, and replacing that with
                # today's title would put words in the Handbook's mouth.
                "name": tr.string(i.item_name),
                "type": i.item_type,
                "url": i.item_url,
                "credit_points": i.credit_points,
            }
            for i in group.items
        ],
        "groups": [requisite_group(child, tr) for child in group.children],
    }


# Same words as app.search.service.QUIZ_PATTERN.
QUIZ = re.compile(r"\b(quiz|quizzes|test|tests)\b", re.IGNORECASE)
_FINAL_EXAM = re.compile(r"\bfinal\b.*\bexam", re.IGNORECASE)
_NUMBER_PREFIX = re.compile(r"^\d+\s*[-–.]\s*")
CARD_ASSESSMENTS = 6


def exam_status(unit: Unit) -> str:
    """The card's exam label: final, exam, quiz, none or unknown.

    Matches app.search.service.exam_status_column, plus "final", which only
    the item's own name can tell: most exam items are just "Examination".
    """
    if unit.has_exam is True:
        final = any(_FINAL_EXAM.search(a.name or "") for a in unit.assessments)
        return "final" if final else "exam"
    if unit.has_exam is False:
        quiz = any(QUIZ.search(" ".join(filter(None, (a.name, a.assessment_type))))
                   for a in unit.assessments)
        return "quiz" if quiz else "none"
    return "unknown"


def _card_name(name: str, raw: str | None, tr: Translation) -> str:
    """The item's name in the reader's language. The stored translation may be
    of the numbered name ("2 - Project") or of the bare one ("Project")."""
    translated = tr.string(name)
    if translated and translated != name:
        return translated
    whole = tr.string(raw.strip()) if raw else None
    if whole and whole != (raw or "").strip():
        return _NUMBER_PREFIX.sub("", whole) or name
    return name


def assessment_items(
    unit: Unit, tr: Translation = NO_TRANSLATION
) -> list[dict[str, str | None]]:
    """Name and weight of each assessment item, for one line on a card.

    "1 - Written" becomes "Written". An item listed once per offering would
    repeat, so each name and weight appears once.
    """
    seen: set[tuple[str, str | None]] = set()
    items = []
    for a in sorted(unit.assessments, key=lambda a: (a.number is None, a.number or 0)):
        name = _NUMBER_PREFIX.sub("", (a.name or a.assessment_type or "").strip())
        if not name or (name, a.weight) in seen:
            continue
        seen.add((name, a.weight))
        items.append({"name": _card_name(name, a.name, tr), "weight": a.weight})
    return items[:CARD_ASSESSMENTS]


def unit_brief(unit: Unit, tr: Translation = NO_TRANSLATION) -> dict[str, Any]:
    """The card shown in search results, on the home page and in a unit header.

    It takes a translation because this is the payload a reader meets first. A
    home page of English unit titles under a Chinese heading is the version of
    "partially translated" that just looks broken.
    """
    return {
        "unit_code": unit.unit_code,
        "title": tr.field("title", unit.title),
        "academic_year": unit.academic_year,
        "credit_points": unit.credit_points,
        "level": tr.value(unit.level),
        "faculty": tr.value(unit.faculty),
        # Untranslated, for links that filter the unit list by faculty.
        "faculty_raw": unit.faculty,
        "has_exam": unit.has_exam,
        "exam_status": exam_status(unit),
        "assessment_count": len(unit.assessments),
        "assessment_items": assessment_items(unit, tr),
        "offerings": [
            {
                "campus": tr.value(o.campus),
                "teaching_period": tr.value(o.teaching_period),
                "attendance_mode": tr.value(o.attendance_mode),
                # Untranslated, for the planner to match against the plan's
                # own campus and period names, and the S1/S2 tag it shows.
                "campus_raw": o.campus,
                "teaching_period_raw": o.teaching_period,
                "short": short_period(o.teaching_period),
            }
            for o in unit.offerings
            if o.offered
        ],
        "source_url": unit.source_url,
        "last_checked": _iso(unit.last_crawled),
        "translation": tr.meta(),
    }


# "1 - Written": the Handbook's generated label. The page formats these itself
# from the type column ("第 1 项 · 书面考核"), so they go out as written.
_NUMBERED_NAME = re.compile(r"^\d+\s*[-–]\s*\S")


def _assessment_name(name: str | None, tr: Translation) -> str | None:
    if name is None or _NUMBERED_NAME.match(name.strip()):
        return name
    return tr.string(name)


_URL = re.compile(r"https?://[^\s()（）<>\"'，。、；]+")


def _links(text: str) -> set[str]:
    return {url.rstrip(".,;:") for url in _URL.findall(text)}


def _resource(item: str, tr: Translation) -> str:
    """A reading-list entry. Its links are what the page makes clickable, so a
    translation that lost or changed one is not used. An entry with no
    translation of its own has its notes translated and its citations kept."""
    def kept(text: str) -> str:
        translated = tr.string(text)
        if not translated or _links(text) - _links(translated):
            return text
        return translated

    # By line first when citations are mixed in: an older translation of the
    # whole entry may still be stored, with the book titles translated too.
    by_line = "\n".join(
        line.replace(line.strip(), kept(line.strip())) if is_note(line) else line
        for line in item.split("\n")
    )
    if by_line != item and notes(item) != [item.strip()]:
        return by_line
    whole = kept(item)
    return whole if whole != item else by_line


def _offering_label(label: str, tr: Translation) -> str:
    """"Second semester, Clayton, Teaching ... (ON-CAMPUS)", part by part.

    A part can hold a comma of its own, so the longest known run goes first.
    """
    parts = label.split(", ")
    out: list[str] = []
    while parts:
        for size in range(len(parts), 0, -1):
            source = ", ".join(parts[:size])
            shown = tr.value(source)
            if size == 1 or (shown and shown != source):
                out.append(shown or source)
                parts = parts[size:]
                break
    return "，".join(out) if out != label.split(", ") else label


def _scope(text: str | None, tr: Translation) -> str | None:
    """The offerings an activity is for, one "• Second semester, ..." a line.
    "Applies to all offerings" stays as it is: the page knows it, and hides it."""
    if not text:
        return text
    return "\n".join(
        f"• {_offering_label(line[2:], tr)}" if line.startswith("• ") and ", " in line else line
        for line in text.split("\n")
    )


def _contacts(groups: list[dict[str, Any]] | None, tr: Translation) -> list[dict[str, Any]]:
    """``offering_labels`` stays as published, because the page matches the
    reader's campus against it; ``offering_labels_text`` is what it shows."""
    return [
        {**group, "contacts": [
            {**contact, "offering_labels_text": [
                _offering_label(label, tr) for label in contact.get("offering_labels") or []
            ]}
            for contact in group.get("contacts") or []
        ]}
        for group in groups or []
    ]


def _translated_links(
    text: str | None, tr: Translation, *, field: str | None = None
) -> str | None:
    """Translate prose containing http(s) links, keeping source if links dropped."""
    if not text:
        return text
    translated = tr.field(field, text) if field else tr.string(text)
    if not translated or translated == text:
        return text
    if _links(text) - _links(translated):
        return text
    return translated


def unit_detail(unit: Unit, tr: Translation = NO_TRANSLATION) -> dict[str, Any]:
    return {
        **unit_brief(unit, tr),
        # False when the Handbook now answers this code with a 404. The page
        # still shows what it last said, under a notice saying so.
        "is_active": unit.is_active,
        "school": tr.value(unit.school),
        "overview": tr.field("overview", unit.overview),
        "areas_of_study": tr.field("areas_of_study", unit.areas_of_study),
        "teaching_approach": tr.field("teaching_approach", unit.teaching_approach),
        "workload_requirements": tr.field("workload_requirements", unit.workload_requirements),
        "assessment_summary": tr.field("assessment_summary", unit.assessment_summary),
        # One string, identical on thousands of units - it lives in the global
        # set rather than being stored 2,596 times.
        "assessment_static_text": tr.string(unit.assessment_static_text),
        # Reading lists are titles and links, shown as published: translating
        # a book title would only make it harder to find.
        "learning_resources": [
            {**group, "items": [_resource(item, tr) for item in group.get("items") or []]}
            for group in unit.learning_resources or []
        ],
        "sca_band": unit.sca_band,
        "study_abroad": unit.study_abroad,
        "contacts": _contacts(unit.contacts, tr),
        "contact_information": _translated_links(
            unit.contact_information, tr, field="contact_information"
        ),
        "enrolment_rules": [
            {
                "group": tr.value(group.get("group")) if group.get("group") else None,
                "items": [_translated_links(item, tr) for item in group.get("items") or []],
            }
            for group in unit.enrolment_rules or []
        ],
        "special_notes": _translated_links(unit.special_notes, tr, field="special_notes"),
        "handbook_statement": _translated_links(
            unit.handbook_statement, tr, field="handbook_statement"
        ),
        "attendance_requirements": _translated_links(
            unit.attendance_requirements, tr, field="attendance_requirements"
        ),
        "fieldwork": _translated_links(unit.fieldwork, tr, field="fieldwork"),
        "other_unit_costs": _translated_links(
            unit.other_unit_costs, tr, field="other_unit_costs"
        ),
        "study_level": tr.value(unit.study_level),
        "eftsl": unit.eftsl,
        "quota_info": _translated_links(unit.quota_info, tr, field="quota_info"),
        "translation": tr.meta(),
        "handbook_version": unit.handbook_version,
        "assessments": [
            {
                "number": a.number,
                "name": _assessment_name(a.name, tr),
                "type": a.assessment_type,
                "weight": a.weight,
                "hurdle": a.hurdle,
                "hurdle_detail": _translated_links(a.hurdle_detail, tr),
                "description": tr.field("assessment_description", a.description),
                "learning_outcomes": a.learning_outcomes,
                "offering_scope": tr.string(a.offering_scope),
                # Untranslated, so a page can match it to the offerings' raw
                # names and split a unit whose semesters are assessed apart.
                "offering_scope_raw": a.offering_scope,
            }
            for a in unit.assessments
        ],
        "requisites": [requisite_group(g, tr) for g in unit.requisite_groups],
        "learning_outcomes": [
            {"code": o.code, "number": o.number, "description": tr.string(o.description)}
            for o in unit.learning_outcomes
        ],
        "activities": [
            {
                "activity_type": a.activity_type,
                "name": a.name,
                "description": _scope(a.description, tr),
            }
            for a in unit.activities
        ],
    }


def official_brief(page: OfficialPage, tr: Translation = NO_TRANSLATION) -> dict[str, Any]:
    return {
        "slug": page.slug,
        "title": tr.field("title", page.title),
        "category": page.category,
        # Which campus the page was written for. The reader has to see this on
        # the card as well as on the page: a student pass in Malaysia is not the
        # Australian subclass 500 visa, and OSHC does not exist there.
        "applies_to": page.applies_to,
        # Listed, not copied: the summary is ours and the page needs a Monash login.
        "requires_sign_in": bool(page.requires_sign_in),
        "tags": list(page.tags or []),
        "summary": tr.field("summary", page.summary),
        "translation": tr.meta(),
        "url": page.canonical_url,
        "status": page.status,
        "last_checked": _iso(page.last_checked),
        "last_changed": _iso(page.last_changed),
    }


def official_detail(page: OfficialPage, tr: Translation = NO_TRANSLATION) -> dict[str, Any]:
    blocks = translate_blocks(page.blocks or [], tr)
    return {
        **official_brief(page, tr),
        # Rebuilt from the translated blocks rather than from the stored
        # outline, so the contents list and the headings it points at cannot
        # end up in two different languages.
        "headings": translated_headings(blocks) if tr.strings else (page.headings or []),
        # ``blocks`` is what the page renders; ``clean_text`` is kept as the
        # fallback for a page crawled before the structured extractor existed.
        "blocks": blocks,
        "clean_text": page.clean_text,
        "source_name": tr.value(page.source.name) if page.source else None,
        "refresh_tier": page.refresh_tier,
    }


def faq_brief(entry: FaqEntry, tr: Translation = NO_TRANSLATION) -> dict[str, Any]:
    return {
        "slug": entry.slug,
        "question": tr.field("question", entry.question),
        "answer": tr.field("answer", entry.answer),
        # Labelled like every other translated source - see TranslationNotice.
        "translation": tr.meta(),
        "category": entry.category,
        "tags": list(entry.tags or []),
        "official_url": entry.official_url
        or (entry.official_page.canonical_url if entry.official_page else None),
        "official_title": entry.official_page.title if entry.official_page else None,
        # Taken from the page the answer is traceable to rather than stored
        # again here: an answer about the 48-hour work limit is Australian
        # because the page it cites is, and the two must never disagree.
        # An answer written for both campuses names each one in its text.
        "applies_to": None if entry.slug in MALAYSIA_PAGES
        else (entry.official_page.applies_to if entry.official_page else None),
        "last_checked": _iso(entry.official_page.last_checked) if entry.official_page else None,
    }


# What a reader is told about who wrote something. Anonymity is decided when
# the post is written and never re-decided here: the author_id is still on the
# row, because a post nobody owns cannot be edited, moderated or answered by
# its own writer, and this is the one place that has to refuse to say the name.
def _writer(row, viewer_id: int | None) -> dict[str, Any]:
    if row.is_anonymous:
        return {
            "author": None,
            "anonymous": True,
            # So the writer can recognise their own anonymous post in a list.
            # It says nothing to anyone else.
            "is_mine": viewer_id is not None and row.author_id == viewer_id,
        }
    return {
        "author": row.author.nickname if row.author else None,
        "anonymous": False,
        "is_mine": viewer_id is not None and row.author_id == viewer_id,
    }


def post_brief(
    post: CommunityPost, viewer_id: int | None = None, voted: set[int] | None = None
) -> dict[str, Any]:
    return {
        "id": post.id,
        "title": post.title,
        "category": post.category,
        "unit_code": post.unit_code,
        **_writer(post, viewer_id),
        "tags": [pt.tag.slug for pt in post.post_tags if pt.tag],
        "answer_count": post.answer_count,
        "vote_count": post.vote_count,
        "viewer_voted": post.id in (voted or set()),
        "is_solved": post.is_solved,
        "is_pinned": post.is_pinned,
        "created_at": _iso(post.created_at),
        "updated_at": _iso(post.updated_at),
    }


def post_detail(
    post: CommunityPost,
    viewer_id: int | None = None,
    voted_posts: set[int] | None = None,
    voted_answers: set[int] | None = None,
) -> dict[str, Any]:
    return {
        **post_brief(post, viewer_id, voted_posts),
        "body": post.body,
        "answers": [
            answer_brief(a, viewer_id, voted_answers)
            for a in post.answers
            if _shown(a)
        ],
    }


def _shown(answer: CommunityAnswer) -> bool:
    """Whether a reply appears in its thread.

    Hidden by a moderator: no. Deleted by its author: only as a placeholder,
    and only while someone else's reply hangs off it - otherwise deleting your
    own reply would silently take other people's with it.
    """
    if answer.is_hidden:
        return False
    if answer.deleted_at is not None:
        return any(_shown(child) for child in answer.children)
    return True


def answer_brief(
    answer: CommunityAnswer, viewer_id: int | None = None, voted: set[int] | None = None
) -> dict[str, Any]:
    """One reply, and the replies to it.

    Nested, because a thread is a thread: on Ed you answer a question and then
    argue about the answer, and a flat list cannot say which remark is about
    which.
    """
    deleted = answer.deleted_at is not None
    return {
        "id": answer.id,
        "parent_id": answer.parent_id,
        # A deleted reply keeps its place and loses its words and its author.
        "body": None if deleted else answer.body,
        "deleted": deleted,
        **(
            {"author": None, "anonymous": True, "is_mine": False}
            if deleted else _writer(answer, viewer_id)
        ),
        "is_accepted": answer.is_accepted,
        "vote_count": answer.vote_count,
        "viewer_voted": answer.id in (voted or set()),
        "created_at": _iso(answer.created_at),
        "replies": [
            answer_brief(child, viewer_id, voted)
            for child in answer.children
            if _shown(child)
        ],
    }


# The graph draws one chip per teaching period, so the long Handbook names have
# to survive as something that fits in a 150px card. Anything unrecognised keeps
# its full name rather than being squeezed into a wrong abbreviation.
_PERIOD_SHORT = (
    ("first semester", "S1"),
    ("second semester", "S2"),
    # Older rows and some fixtures spell the two semesters this way round.
    ("semester 1", "S1"),
    ("semester 2", "S2"),
    ("summer semester a", "SA"),
    ("summer semester b", "SB"),
    ("winter semester", "W"),
    ("full year", "FY"),
    # Malaysia's own intake. It has no Clayton equivalent, and spelled out it is
    # longer than the card it sits on.
    ("october intake", "OCT"),
    ("monash indonesia", "IDN"),
    ("trimester ", "TM"),
    ("teaching period ", "TP"),
    ("research quarter ", "RQ"),
    ("term ", "T"),
)

# Chips read as a timeline, so they are ordered like one rather than by the row
# order the Handbook happened to publish.
_PERIOD_ORDER = {short: rank for rank, short in enumerate(
    ("S1", "S2", "SA", "SB", "W", "OCT", "FY")
)}


def period_rank(short: str | None) -> tuple[int, str]:
    return (_PERIOD_ORDER.get(short or "", len(_PERIOD_ORDER)), short or "")


def short_period(name: str | None) -> str | None:
    """"First semester (extended)" -> "S1". Numbered periods keep their number."""
    if not name:
        return None
    lowered = name.strip().lower()
    for prefix, short in _PERIOD_SHORT:
        if lowered.startswith(prefix):
            tail = lowered[len(prefix):].strip()
            return f"{short}{tail}" if prefix.endswith(" ") and tail[:1].isdigit() else short
    return name


def tree_node(
    unit: Unit | None,
    code: str,
    depth: int,
    campus: str | None,
    tr: Translation = NO_TRANSLATION,
) -> dict[str, Any]:
    """One card in the unit tree.

    ``unit`` is None for a code the Handbook names as a requisite but does not
    publish for this year. Those are drawn greyed rather than dropped: a
    prerequisite that no longer exists is something a student planning a degree
    needs to see, and silently deleting the node makes the rule look satisfiable.
    """
    if unit is None:
        return {
            "unit_code": code,
            "title": None,
            "depth": depth,
            "in_year": False,
            "offered_at_campus": False,
            "periods": [],
            "offerings": [],
            "prefix": code[:3],
        }

    offerings = [o for o in unit.offerings if o.offered]
    here = [o for o in offerings if not campus or o.campus == campus]
    periods: list[str] = []
    for offering in here or offerings:
        label = short_period(offering.teaching_period)
        if label and label not in periods:
            periods.append(label)
    periods.sort(key=period_rank)
    return {
        "unit_code": unit.unit_code,
        "title": tr.field("title", unit.title),
        "credit_points": unit.credit_points,
        "level": tr.value(unit.level),
        "prefix": unit.subject_prefix or unit.unit_code[:3],
        "depth": depth,
        "in_year": True,
        "offered_at_campus": bool(here) if campus else True,
        "periods": periods,
        "offerings": [
            {
                "campus": tr.value(o.campus),
                "campus_raw": o.campus,
                "teaching_period": tr.value(o.teaching_period),
                "short": short_period(o.teaching_period),
            }
            for o in offerings
        ],
        "source_url": unit.source_url,
        "translation": tr.meta(),
    }


def course_brief(course: Course, tr: Translation = NO_TRANSLATION) -> dict[str, Any]:
    """The row in the course picker.

    It takes a translation for the same reason ``unit_brief`` does: a list of
    English degree names under a Chinese heading is the version of "partially
    translated" that just looks broken.
    """
    return {
        "course_code": course.course_code,
        "title": tr.field("title", course.title),
        # An abbreviation is a mark, not a sentence: BCompSci stays BCompSci.
        "abbreviated_name": course.abbreviated_name,
        "credit_points": course.credit_points,
        "course_type": tr.value(course.course_type),
        # A closed-list value used for grouping and filtering.  The translated
        # display value is useful to API clients, but the UI also needs the
        # source key so it can select a reviewed label rather than grouping on
        # whatever an older machine-translation row happened to contain.
        "course_type_raw": course.course_type,
        "faculty": tr.value(course.faculty),
        "campuses": [tr.value(c) for c in course.campuses or []],
        "campuses_raw": list(course.campuses or []),
        "duration_years": course.duration_years,
        "academic_year": course.academic_year,
    }


def course_detail(course: Course, tr: Translation = NO_TRANSLATION) -> dict[str, Any]:
    """The header of a degree page. The structure is assembled by the router."""
    return {
        **course_brief(course, tr),
        "is_active": course.is_active,
        "aqf_level": tr.value(course.aqf_level),
        "cricos_code": course.cricos_code,
        "school": tr.value(course.school),
        "overview": tr.field("overview", course.overview),
        "reference_links": course.reference_links or [],
        # structure_text and requirements_text stay in the database and out of
        # this payload. They are five thousand characters that nothing renders,
        # and shipping them untranslated on a Chinese page would be worse than
        # not shipping them at all.
        "source_url": course.source_url,
        "last_checked": _iso(course.last_crawled),
        "translation": tr.meta(),
    }


def area_of_study_detail(aos: AreaOfStudy, tr: Translation = NO_TRANSLATION) -> dict[str, Any]:
    return {
        "aos_code": aos.aos_code,
        "title": tr.field("title", aos.title),
        "aos_type": tr.value(aos.aos_type),
        "study_level": tr.value(aos.study_level),
        "credit_points": aos.credit_points,
        "faculty": tr.value(aos.faculty),
        "overview": tr.field("overview", aos.overview),
        "reference_links": aos.reference_links or [],
        "academic_year": aos.academic_year,
        "source_url": aos.source_url,
        "last_checked": _iso(aos.last_crawled),
        "translation": tr.meta(),
    }
