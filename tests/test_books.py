"""Every coded paper strategy reaches the Strategy Tester, with a letter that follows the written rule."""

from __future__ import annotations

import pytest

from lemma.forwardtest import books, bot, round21


@pytest.fixture(autouse=True)
def empty(monkeypatch, tmp_path):
    monkeypatch.setattr(bot, "DIR", tmp_path / "forward-bot")


def test_every_paper_book_is_in_the_catalog_and_the_listing():
    live = {s["rule"] for s in books.statuses()}  # every round<N>.py
    assert live | round21.LOCAL == set(books.catalog())  # a round is not finished until its books are in config/paper_books.yaml
    got = books.listing()
    assert {b["rule"] for b in got} == live
    assert all(b["name"] and b["what"] and b["warning"] and b["grade"] in "ABCD" for b in got)


GOOD = {"sharpe": 1.6, "max_drawdown_pct": 20}
YEARS = {2023: 10.0, 2024: 10.0, 2025: 20.0, 2026: 10.0}


@pytest.mark.parametrize(("review", "tested", "years", "letter"), [
    ("HOLDS", GOOD, YEARS, "A"),
    ("HOLDS", GOOD | {"sharpe": 1.2}, YEARS, "B"),
    ("WEAKER", GOOD, YEARS, "C"),
    ("HOLDS", GOOD | {"max_drawdown_pct": 26}, YEARS, "C"),
    ("WEAKER", GOOD | {"sharpe": 0.9}, YEARS, "D"),
    ("HOLDS", GOOD, {2024: -6.0, 2025: 175.0, 2026: -11.0}, "D"),  # one year made all of it
    ("HOLDS", GOOD, {2021: 60.0, 2022: 9.0, 2024: 1.0, 2025: 0.0, 2026: 4.0}, "D"),  # stopped paying
])
def test_letters(review, tested, years, letter):
    assert books.grade(review, tested, years)["grade"] == letter
