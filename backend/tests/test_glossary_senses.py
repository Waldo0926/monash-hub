"""A word with a second meaning gets the agreed wording only as the term.

Every sentence is from the live site, shortened.
"""
from __future__ import annotations

import pytest
from app.knowledge.glossary import LOCALES, SENSES, TERMS, misread_sense, protect, terms_in
from app.knowledge.structure_zh import STRUCTURE_ZH

from crawler.translate.engine import stored_ok

TERM = {
    "mark": (
        "You must achieve at least 45% of the marks available to meet the hurdle requirement.",
        "regardless of the total marks you achieve",
        "A request for a re-mark will be successful.",
        "Participation marks",
        "Achieve a minimum mark of 50% in the assessment task.",
        "the marks awarded for the first attempt",
    ),
    "offering": (
        "Final offering S1 2027",
        "For the Caulfield offering of this unit, you must have Chief Examiner approval.",
        "The content of the unit will vary each offering to reflect contemporary issues.",
        "Enrolment capacity varies by offering:",
        "Non-standard dates will apply for this offering.",
        "check the handbook for 2027 offerings.",
        "enrolling in the Semester One offering you must at least be enrolled in",
        "The semester 2 offering of this unit is open to students",
    ),
    "examination": (
        "Final examination (2 hours and 10 minutes)",
        "Objective Structured Clinical Examination (OSCE) (60 minutes)",
        "Juris Doctor examination dates",
        "Examination of the thesis",
        "completion of the Written and Clinical Examination is sufficient.",
        "bring to an examination, or the type of examination",
        "Supplementary and special (deferred) examinations",
    ),
    "results": (
        "Results",
        "Withheld (WH) and missing results",
        "within the 10 working days after release of results",
        "Students can access and print their results via Web Enrolment System (WES)",
        "IELTS/TOEFL test results (must be valid for two years)",
        "dates published in the official results calendar",
        "To have your results credited to your Monash course",
    ),
    "withdraw": (
        "If you wish to withdraw from a Global Study Tour",
        "Last day to withdraw from units without incurring fees",
        "Use WES to add or withdraw from most units.",
        "If you withdraw early from a unit",
        "To withdraw, ask for a refund to your bank account.",
    ),
    "withdrawal": (
        "Census dates - unit withdrawal dates for all teaching periods",
        "Late withdrawal can affect your ability to apply",
        "Withdrawal without penalty",
        "the start of the withdrawal fail period",
        "a valid reason for your withdrawal",
    ),
}

EVERYDAY = {
    "mark": (
        "Your faculty then marks you course complete, usually within 10 days.",
        "We will mark you as course complete.",
        "LAW4342 Patents, trade marks",
        "Develop an experimental approach to mark making techniques",
        "Orientation marks the official start to the semester",
        "Monash Prato marks 25 years",
        "the examiners have 4-6 weeks to mark the submission",
        "the opportunity to make their mark on the world",
        "soft tissue injury in relation to bite mark evidence",
    ),
    "offering": (
        "offering you direct exposure to the industry",
        "The Victorian Bar is offering up to six paid internship positions",
        "Our courses are flexible, while offering the formal accreditation you would expect.",
        "a student-run group offering support services and social events",
        "develop and deliver offerings that meet customer needs",
        "In 2024, we will begin offering ECP in our second clinical period",
        "by offering low-cost dispute resolution services",
    ),
    "examination": (
        "an examination of the principles of equity",
        "perform relevant physical examinations",
        "pertension with patient history and clinical examination.",
        "Perform obstetric ultrasound examinations competently",
        "critical examination of the operation of criminal law",
        "fingerprints; ballistics; toolmarks; document examination",
    ),
    "results": (
        "Interpret the results of data analysis",
        "communicate research results to a wider audience",
        "use the results to draw conclusions and lessons",
        "Radon-Nikodym theorem, approximation results for the Lebesgue measure.",
        "Discuss results for a technical audience",
        "a suspension that results in a fail",
        "Your original research results will be presented orally",
    ),
    "withdraw": (
        "You may not use the Card to withdraw cash.",
        "you can withdraw consent at any time",
        "You may withdraw your application anytime before the assessment.",
        "You may withdraw or transfer money using the machines.",
        "the right to add new elective offerings or withdraw any of the listed units",
    ),
    "withdrawal": (
        "Daily withdrawal limit",
        "EPF withdrawal",
        "your bank may charge you a fee for overseas withdrawals.",
        "options and safe withdrawal management",
        "safe alcohol and drug withdrawal management",
    ),
}


def pinned(term: str, text: str) -> bool:
    agreed = TERMS[term]["zh"]
    found = agreed in [wording for _written, wording in terms_in(text, "zh")]
    # Both engines have to agree: one is given the terms, one the masks.
    assert found == (agreed in protect(text, "zh")[1])
    return found


@pytest.mark.parametrize(
    ("term", "text"), [(term, text) for term, texts in TERM.items() for text in texts])
def test_the_term_keeps_its_agreed_wording(term: str, text: str) -> None:
    assert pinned(term, text)
    assert not misread_sense(text, f"某某{TERMS[term]['zh']}")


@pytest.mark.parametrize(
    ("term", "text"), [(term, text) for term, texts in EVERYDAY.items() for text in texts])
def test_the_everyday_word_is_left_to_the_model(term: str, text: str) -> None:
    assert not pinned(term, text)
    # Stored before the rule: translated again on the next run.
    assert misread_sense(text, f"某某{TERMS[term]['zh']}")
    assert not stored_ok(text, f"某某{TERMS[term]['zh']}")
    assert not misread_sense(text, "某某")


def test_a_sentence_with_both_senses_may_have_the_wording() -> None:
    text = "We mark you as present, and your marks are released later."
    assert pinned("mark", text)
    assert not misread_sense(text, "我们将你标记为出席，分数稍后公布。")


def test_a_sentence_is_judged_on_its_own() -> None:
    text = "Your results are released in July.\nInterpret the results of data analysis"
    found, replaced = terms_in(text, "zh"), protect(text, "zh")[1]
    assert "成绩" in [agreed for _written, agreed in found]
    assert replaced.count("成绩") == 1


def test_every_sense_belongs_to_a_glossary_entry() -> None:
    for term in SENSES:
        assert all(TERMS[term].get(locale) for locale in LOCALES), term


def test_reviewed_wording_is_never_taken_for_a_mistake() -> None:
    """It would be sent back every night and come out the same."""
    wrong = [source for source, done in STRUCTURE_ZH.items() if misread_sense(source, done)]
    assert wrong == []
