"""Metamorphic & property-based tests for bilingual search normalization and glossary protection."""
from __future__ import annotations

from app.knowledge.glossary import (
    TERMS,
    facts_kept,
    placeholders_survived,
    protect,
    restore,
)
from app.search import english
from app.search.chinese import concept_runs
from app.search.normalise import fold
from app.search.t2s_data import SIMPLIFIED, TRADITIONAL
from hypothesis import given, settings
from hypothesis import strategies as st


@given(text=st.text(max_size=120))
@settings(max_examples=200)
def test_fold_is_idempotent_and_normalises_fullwidth(text: str) -> None:
    folded = fold(text)
    assert fold(folded) == folded
    assert "  " not in folded


@given(
    code=st.from_regex(r"[A-Z]{3}[0-9]{4}", fullmatch=True),
    cn_idx=st.integers(min_value=0, max_value=len(TRADITIONAL) - 1),
)
@settings(max_examples=150)
def test_fullwidth_and_traditional_fold_to_canonical_form(code: str, cn_idx: int) -> None:
    # Full-width ASCII maps back to half-width ASCII.
    fullwidth_code = "".join(chr(ord(ch) + 0xFEE0) for ch in code)
    assert fold(fullwidth_code) == code

    # Traditional character maps to the same folded character as its Simplified counterpart.
    trad_ch = TRADITIONAL[cn_idx]
    simp_ch = SIMPLIFIED[cn_idx]
    assert fold(trad_ch) == fold(simp_ch)


TRADITIONAL_SIMPLIFIED_PAIRS = [
    ("學生簽證續簽", "学生签证续签"),
    ("學籍統計日退課", "学籍统计日退课"),
    ("特殊考慮申請", "特殊考虑申请"),
    ("補考時間", "补考时间"),
]


def test_traditional_and_simplified_produce_identical_concept_runs() -> None:
    for trad, simp in TRADITIONAL_SIMPLIFIED_PAIRS:
        assert concept_runs(trad) == concept_runs(simp)


@given(
    term=st.sampled_from(["census date", "hurdle", "WAM", "credit points", "intermission", "prohibition"]),
    prefix=st.text(alphabet="abcdefghijklmnopqrstuvwxyz ,.", min_size=0, max_size=30),
    suffix=st.text(alphabet="abcdefghijklmnopqrstuvwxyz ,.", min_size=0, max_size=30),
)
@settings(max_examples=150)
def test_glossary_protect_restore_roundtrip_preserves_protected_terms(
    term: str, prefix: str, suffix: str
) -> None:
    # Ensure isolated word boundaries around the protected term.
    sentence = f"{prefix} {term} {suffix}".strip()
    masked, kept = protect(sentence, "zh")
    expected_zh = TERMS[term]["zh"]
    assert expected_zh in kept
    assert placeholders_survived(masked, len(kept))
    restored = restore(masked, kept)
    assert expected_zh in restored


@given(
    amount=st.integers(min_value=100, max_value=99999),
    unit_code=st.from_regex(r"[A-Z]{3}[0-9]{4}", fullmatch=True),
)
def test_facts_kept_catches_currency_or_number_corruption(amount: int, unit_code: str) -> None:
    src = f"Tuition fee for {unit_code} is RM{amount} via https://monash.edu.my/fees"
    good = f"{unit_code} 的学费为 RM{amount}，详见 https://monash.edu.my/fees"
    bad_currency = f"{unit_code} 的学费为 AUD{amount}，详见 https://monash.edu.my/fees"
    bad_number = f"{unit_code} 的学费为 RM{amount + 1}，详见 https://monash.edu.my/fees"
    bad_url = f"{unit_code} 的学费为 RM{amount}，详见 https://monash.edu.my/other"

    assert facts_kept(src, good)
    assert not facts_kept(src, bad_currency)
    assert not facts_kept(src, bad_number)
    assert not facts_kept(src, bad_url)


@given(unit_code=st.from_regex(r"[A-Z]{3}[0-9]{4}", fullmatch=True))
def test_english_variants_never_corrupt_unit_codes(unit_code: str) -> None:
    query = f"{unit_code} supp exam"
    variants = english.variants(query)
    assert all(unit_code.lower() in v.lower() for v in variants)
    assert query not in variants
