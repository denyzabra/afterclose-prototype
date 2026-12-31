"""Tests for solver.py. Edited copies of the case data are used, never edited files."""

import json
from pathlib import Path

import pytest

from solver import decide, solve

ROOT = Path(__file__).parent.parent
LABELS = json.loads((ROOT / "labels.json").read_text())["labels"]


def load(case):
    """Return a fresh copy of one case's terms and accounts."""
    folder = ROOT / "cases" / case
    terms = json.loads((folder / "terms.json").read_text())
    accounts = json.loads((folder / "accounts.json").read_text())
    return terms, accounts


@pytest.mark.parametrize("case", LABELS)
def test_every_case_matches_its_label(case):
    assert solve(ROOT / "cases" / case) == LABELS[case]


# In pair1_a covenant EBITDA is 25,000,000, so the debt sets the ratio.
@pytest.mark.parametrize(
    "total_debt, action",
    [
        (100_000_000, "CERTIFY"),  # exactly 4.00
        (100_075_000, "REPORT_BREACH"),  # 4.003, which also displays as 4.00
    ],
)
def test_limit_uses_the_unrounded_ratio(total_debt, action):
    terms, accounts = load("pair1_a")
    accounts["total_debt"] = total_debt
    answer = decide(terms, accounts)
    assert answer["action"] == action
    assert answer["ratio"] == "4.00"


# pair1_b breaches only because its amendment cuts the cap to 20%.
@pytest.mark.parametrize("change", [{"signed": False}, {"effective": "2026-10-01"}])
def test_unsigned_or_future_amendment_is_ignored(change):
    terms, accounts = load("pair1_b")
    terms["amendments"][0].update(change)
    assert decide(terms, accounts) == LABELS["pair1_a"]


def test_unsigned_amendment_counts_as_missing_when_referenced():
    terms, accounts = load("pair2_a")
    terms["amendments"][0]["signed"] = False
    assert decide(terms, accounts) == LABELS["pair2_b"]


@pytest.mark.parametrize("base_ebitda", [0, -20_000_000])
def test_zero_or_negative_ebitda_raises_an_error(base_ebitda):
    terms, accounts = load("pair1_a")
    accounts["base_ebitda"] = base_ebitda
    with pytest.raises(ValueError, match="Covenant EBITDA"):
        decide(terms, accounts)
