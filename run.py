"""Print one table that scores the solver and the three fixed-action policies."""

import json
from pathlib import Path

from grader import grade_pair, grade_task
from policies import POLICIES
from solver import solve

ROOT = Path(__file__).parent


def score(answers, labels, pairs):
    """Grade one answer per case. Return (tasks passed, pairs passed)."""
    grades = {case: grade_task(answers[case], labels[case]) for case in labels}
    tasks_passed = sum(grade["passed"] for grade in grades.values())
    pairs_passed = sum(grade_pair(grades[a], grades[b]) for a, b in pairs)
    return tasks_passed, pairs_passed


def main():
    data = json.loads((ROOT / "labels.json").read_text())
    labels, pairs = data["labels"], data["pairs"]

    # Each row has a name and a dictionary of case name to answer.
    rows = {
        "Reference solver (self-check)": {
            case: solve(ROOT / "cases" / case) for case in labels
        }
    }
    for name, answer in POLICIES.items():
        rows[name] = {case: answer for case in labels}

    print(f"{'Policy':<31}{'Tasks passed':<15}Pairs passed")
    for name, answers in rows.items():
        tasks_passed, pairs_passed = score(answers, labels, pairs)
        tasks = f"{tasks_passed} of {len(labels)}"
        print(f"{name:<31}{tasks:<15}{pairs_passed} of {len(pairs)}")


if __name__ == "__main__":
    main()
