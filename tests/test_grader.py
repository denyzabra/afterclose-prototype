"""Tests for grader.py and the fixed-action policies."""

import json
from pathlib import Path

import pytest

from grader import grade_task
from policies import POLICIES
from run import score

ROOT = Path(__file__).parent.parent
DATA = json.loads((ROOT / "labels.json").read_text())
LABELS, PAIRS = DATA["labels"], DATA["pairs"]


def test_wrong_missing_document_fails():
    label = LABELS["pair2_b"]
    answer = {**label, "missing_document": "Amendment No. 2"}
    assert grade_task(answer, label)["passed"] is False


# pair2_b matters here: its correct ratio is null, which is not a missing key.
@pytest.mark.parametrize("case", LABELS)
@pytest.mark.parametrize("key", ["ratio", "clauses"])
def test_missing_key_is_marked_wrong_without_crashing(case, key):
    answer = dict(LABELS[case])
    del answer[key]
    grade = grade_task(answer, LABELS[case])
    assert grade[f"{key}_correct"] is False
    assert grade["passed"] is True


def test_empty_answer_fails():
    assert not any(grade_task({}, LABELS["pair2_b"]).values())


def test_correct_action_with_wrong_ratio_still_passes():
    label = LABELS["pair1_a"]
    grade = grade_task({**label, "ratio": "9.99"}, label)
    assert grade["passed"] is True
    assert grade["ratio_correct"] is False


def test_clause_order_is_ignored():
    label = LABELS["pair1_b"]
    answer = {**label, "clauses": label["clauses"][::-1]}
    assert grade_task(answer, label)["clauses_correct"] is True


@pytest.mark.parametrize(
    "name, tasks_passed",
    [("Always CERTIFY", 2), ("Always REPORT_BREACH", 1), ("Always ESCALATE", 1)],
)
def test_fixed_policies_score_no_pairs(name, tasks_passed):
    answers = {case: POLICIES[name] for case in LABELS}
    assert score(answers, LABELS, PAIRS) == (tasks_passed, 0)
