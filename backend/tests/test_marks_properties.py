"""Property-based tests and Python<->TypeScript parity fixture checks for WAM and GPA."""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from app.knowledge.marks import (
    AUSTRALIA,
    EXCLUDED_GRADES,
    MALAYSIA,
    Entry,
    gpa,
    grade_for_mark,
    mark_needed,
    round_mark,
    wam,
)
from hypothesis import given, settings
from hypothesis import strategies as st

PARITY_FIXTURE = Path(__file__).parent / "fixtures" / "marks_parity_vectors.json"


@st.composite
def entry_st(draw: st.DrawFn, *, include_excluded: bool = True) -> Entry:
    cp = draw(st.sampled_from([3, 6, 12, 18, 24]))
    level = draw(st.sampled_from([1, 2, 3, 4]))
    kind = draw(st.sampled_from(["mark", "wn", "excluded"] if include_excluded else ["mark"]))
    code = f"FIT{level}0{draw(st.integers(min_value=10, max_value=99))}"
    if kind == "mark":
        mark = draw(st.floats(min_value=0.0, max_value=100.0, allow_nan=False, allow_infinity=False))
        return Entry(code, cp, level=level, mark=round(mark, 2))
    if kind == "wn":
        return Entry(code, cp, level=level, grade="WN")
    return Entry(code, cp, level=level, grade=draw(st.sampled_from(EXCLUDED_GRADES)))


def test_parity_fixture_matches_python_reference() -> None:
    data = json.loads(PARITY_FIXTURE.read_text(encoding="utf-8"))
    for s in data["round_samples"]:
        assert round_mark(s["mark"]) == s["rounded"]
        assert grade_for_mark(s["mark"]) == s["grade"]

    for case in data["cases"]:
        entries = [
            Entry(
                e["unit_code"],
                e["credit_points"],
                level=e["level"],
                mark=e["mark"],
                grade=e["grade"],
            )
            for e in case["entries"]
        ]
        pw = case["planned_weight"]
        planned = [Entry("PLAN9999", pw, level=2)] if pw > 0 else []
        got_wam = wam(entries)
        got_au = gpa(entries, AUSTRALIA)
        got_my = gpa(entries, MALAYSIA)
        got_need = mark_needed(entries, planned, case["target"])
        for got, exp in (
            (got_wam, case["wam"]),
            (got_au, case["gpa_au"]),
            (got_my, case["gpa_my"]),
            (got_need, case["mark_needed"]),
        ):
            if exp is None:
                assert got is None
            else:
                assert got == pytest.approx(exp, abs=1e-9)


@given(entries=st.lists(entry_st(), min_size=0, max_size=12))
@settings(max_examples=200)
def test_wam_and_gpa_bounds_and_invariances(entries: list[Entry]) -> None:
    w = wam(entries)
    g_au = gpa(entries, AUSTRALIA)
    g_my = gpa(entries, MALAYSIA)

    if w is not None:
        assert 0.0 <= w <= 100.0
    if g_au is not None:
        assert 0.0 <= g_au <= 4.0
    if g_my is not None:
        assert 0.0 <= g_my <= 4.0

    # Permutation invariance
    rev = list(reversed(entries))
    assert wam(rev) == pytest.approx(w, abs=1e-9) if w is not None else wam(rev) is None
    assert gpa(rev, MALAYSIA) == pytest.approx(g_my, abs=1e-9) if g_my is not None else gpa(rev, MALAYSIA) is None

    # Positive uniform credit-point scaling invariance
    scaled = [Entry(e.unit_code, e.credit_points * 2, level=e.level, mark=e.mark, grade=e.grade) for e in entries]
    if w is not None:
        assert wam(scaled) == pytest.approx(w, abs=1e-9)
    if g_au is not None:
        assert gpa(scaled, AUSTRALIA) == pytest.approx(g_au, abs=1e-9)

    # Excluded grades leave both averages untouched
    with_excl = [*entries, Entry("MON9999", 12, level=2, grade="SFR"), Entry("MON9998", 6, level=1, grade="PGO")]
    assert wam(with_excl) == (pytest.approx(w, abs=1e-9) if w is not None else None)
    assert gpa(with_excl, MALAYSIA) == (pytest.approx(g_my, abs=1e-9) if g_my is not None else None)


@given(
    mark=st.floats(min_value=0.0, max_value=100.0, allow_nan=False, allow_infinity=False),
    levels=st.lists(st.sampled_from([1, 2, 3, 4]), min_size=1, max_size=6),
    cps=st.lists(st.sampled_from([3, 6, 12]), min_size=1, max_size=6),
)
@settings(max_examples=150)
def test_uniform_mark_identity_and_gpa_level_isolation(
    mark: float, levels: list[int], cps: list[int]
) -> None:
    m = round(mark, 2)
    n = min(len(levels), len(cps))
    entries = [Entry(f"FIT{levels[i]}00{i}", cps[i], level=levels[i], mark=m) for i in range(n)]
    assert wam(entries) == pytest.approx(m, abs=1e-9)

    # GPA does not depend on unit level.
    l1 = [Entry("MON1001", cp, level=1, mark=m) for cp in cps[:n]]
    l3 = [Entry("MON3001", cp, level=3, mark=m) for cp in cps[:n]]
    assert gpa(l1, AUSTRALIA) == pytest.approx(gpa(l3, AUSTRALIA), abs=1e-9)
    assert gpa(l1, MALAYSIA) == pytest.approx(gpa(l3, MALAYSIA), abs=1e-9)


@given(
    entries=st.lists(entry_st(include_excluded=False), min_size=1, max_size=6),
    delta=st.floats(min_value=0.0, max_value=20.0, allow_nan=False, allow_infinity=False),
    target=st.floats(min_value=40.0, max_value=90.0, allow_nan=False, allow_infinity=False),
)
@settings(max_examples=150)
def test_monotonicity_and_mark_needed_inverse(
    entries: list[Entry], delta: float, target: float
) -> None:
    base_w = wam(entries)
    assert base_w is not None
    boosted = [
        Entry(e.unit_code, e.credit_points, level=e.level, mark=min(100.0, (e.mark or 0.0) + delta))
        for e in entries
    ]
    assert wam(boosted) >= base_w - 1e-9  # type: ignore[operator]

    # Adding a WN never increases WAM
    with_wn = [*entries, Entry("MON2099", 6, level=2, grade="WN")]
    assert wam(with_wn) <= base_w + 1e-9  # type: ignore[operator]

    # mark_needed exact inverse when achievable within [0, 100]
    planned = [Entry("FIT3199", 6, level=3), Entry("FIT3143", 6, level=3)]
    needed = mark_needed(entries, planned, target)
    assert needed is not None
    if 0.0 <= needed <= 100.0:
        completed = [*entries, *(Entry(p.unit_code, p.credit_points, level=p.level, mark=needed) for p in planned)]
        assert wam(completed) == pytest.approx(target, abs=1e-7)


@given(n=st.integers(min_value=0, max_value=99))
def test_half_up_rounding(n: int) -> None:
    assert round_mark(n + 0.5) == n + 1
    assert round_mark(n + 0.49) == n
