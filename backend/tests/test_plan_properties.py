"""Property-based tests for Slot ordering, Handbook year fallback, and recursive requisite trees."""
from __future__ import annotations

from types import SimpleNamespace

from app.handbook.plan import PERIOD_ORDER, Slot, _evaluate, handbook_year_for
from hypothesis import given, settings
from hypothesis import strategies as st

STANDARD_PERIODS = [*PERIOD_ORDER, "Full year", "Full year extended"]
UNIT_POOL = ["FIT1045", "FIT1008", "FIT2004", "FIT2014", "FIT2099", "FIT3155", "MAT1830", "MAT1841"]


@st.composite
def slot_st(draw: st.DrawFn) -> Slot:
    return Slot(
        year=draw(st.integers(min_value=2024, max_value=2028)),
        period=draw(st.sampled_from(STANDARD_PERIODS)),
    )


def requisite_tree_st(max_leaves: int = 4) -> st.SearchStrategy[SimpleNamespace]:
    def make_leaf(
        codes: list[str],
        connector: str,
        req_type: str,
    ) -> SimpleNamespace:
        return SimpleNamespace(
            requisite_type=req_type,
            connector=connector,
            items=[SimpleNamespace(item_code=c) for c in codes],
            children=[],
            raw_text="prose rule",
            description="prose rule",
        )

    leaf = st.builds(
        make_leaf,
        codes=st.lists(st.sampled_from(UNIT_POOL), min_size=1, max_size=max_leaves),
        connector=st.sampled_from(["AND", "OR", "TEXT"]),
        req_type=st.sampled_from(["prerequisite", "corequisite"]),
    )

    def extend(children: st.SearchStrategy[SimpleNamespace]) -> st.SearchStrategy[SimpleNamespace]:
        return st.builds(
            lambda conn, req_t, ch, codes: SimpleNamespace(
                requisite_type=req_t,
                connector=conn,
                items=[SimpleNamespace(item_code=c) for c in codes],
                children=ch,
                raw_text="nested prose",
                description="nested prose",
            ),
            conn=st.sampled_from(["AND", "OR"]),
            req_t=st.sampled_from(["prerequisite", "corequisite"]),
            ch=st.lists(children, min_size=1, max_size=3),
            codes=st.lists(st.sampled_from(UNIT_POOL), min_size=0, max_size=2),
        )

    return st.recursive(leaf, extend, max_leaves=10)


@given(a=slot_st(), b=slot_st(), c=slot_st())
@settings(max_examples=250)
def test_slot_finishes_before_is_strict_partial_order(a: Slot, b: Slot, c: Slot) -> None:
    # Irreflexive
    assert not a.finishes_before(a)
    # Asymmetric
    if a.finishes_before(b):
        assert not b.finishes_before(a)
        assert a.finishes_by(b)
    # Transitive
    if a.finishes_before(b) and b.finishes_before(c):
        assert a.finishes_before(c)
    # Corequisite finishes_by is reflexive
    assert a.finishes_by(a)


@given(
    year=st.integers(min_value=2024, max_value=2028),
    p1=st.sampled_from(["First semester", "Second semester", "Summer semester A"]),
    p2=st.sampled_from(["Full year", "Full year extended"]),
)
def test_full_year_units_never_finish_before_same_year_semesters(year: int, p1: str, p2: str) -> None:
    sem = Slot(year, p1)
    fy = Slot(year, p2)
    assert not fy.finishes_before(sem)
    assert not sem.finishes_before(fy)
    assert fy.finishes_before(Slot(year + 1, p1))


@given(
    target_year=st.integers(min_value=2020, max_value=2032),
    loaded=st.lists(st.integers(min_value=2022, max_value=2030), min_size=0, max_size=6, unique=True),
    fallback=st.integers(min_value=2022, max_value=2030),
)
def test_handbook_year_for_invariants(target_year: int, loaded: list[int], fallback: int) -> None:
    chosen = handbook_year_for(target_year, loaded, fallback)
    if not loaded:
        assert chosen == fallback
    elif target_year in loaded:
        assert chosen == target_year
    else:
        assert chosen in loaded
        earlier = [y for y in loaded if y <= target_year]
        if earlier:
            assert chosen == max(earlier)
        else:
            assert chosen == min(loaded)


@given(
    tree=requisite_tree_st(),
    done_units=st.dictionaries(
        keys=st.sampled_from(UNIT_POOL),
        values=slot_st(),
        max_size=6,
    ),
    at=slot_st(),
    extra_code=st.sampled_from(UNIT_POOL),
)
@settings(max_examples=200)
def test_requisite_tree_monotonicity_and_uncertainty_preservation(
    tree: SimpleNamespace,
    done_units: dict[str, Slot],
    at: Slot,
    extra_code: str,
) -> None:
    res = _evaluate(tree, done_units, at)
    # Adding a unit strictly earlier never turns a satisfied tree into unsatisfied.
    earlier = Slot(at.year - 2, "First semester")
    extended = {**done_units, extra_code: earlier}
    res_ext = _evaluate(tree, extended, at)
    if res.satisfied:
        assert res_ext.satisfied

    # When an evaluation has unmet=None and unverified=True, satisfied must be False.
    if res.unverified and res.unmet is None:
        assert not res.satisfied

    # If a root OR group has a direct TEXT child and no branch is satisfied, it must stay unverified without hard unmet.
    root_or = SimpleNamespace(
        requisite_type="prerequisite",
        connector="OR",
        items=[],
        children=[
            SimpleNamespace(
                requisite_type="prerequisite",
                connector="TEXT",
                items=[],
                children=[],
                raw_text="permission of chief examiner",
                description="permission of chief examiner",
            ),
            tree,
        ],
        raw_text="",
        description="",
    )
    or_res = _evaluate(root_or, done_units, at)
    if not or_res.satisfied:
        assert or_res.unverified and or_res.unmet is None
