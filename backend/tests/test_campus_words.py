"""Campus names in a search, typed the way Chinese is: with no space around the English word."""
from __future__ import annotations

import pytest

from app.search.service import campus_in_query


@pytest.mark.parametrize(("query", "expected"), [
    ("clayton怎么租房", ("australia", "怎么租房")),
    ("clayton 怎么租房", ("australia", "怎么租房")),
    ("sunway附近租房", ("malaysia", "附近租房")),
    # A hint picks the campus and stays in the query.
    ("emgs怎么查进度", ("malaysia", "emgs怎么查进度")),
    ("oshc怎么买", ("australia", "oshc怎么买")),
])
def test_a_campus_word_is_found_right_next_to_chinese(query, expected):
    assert campus_in_query(query) == expected


@pytest.mark.parametrize("query", ["mumbai", "maximum credit"])
def test_a_campus_word_inside_a_longer_word_is_not_a_campus(query):
    assert campus_in_query(query) == (None, query)
