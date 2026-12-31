"""Grader: compares answers with their labels."""


def grade_task(answer, label):
    """Grade one answer. Only "passed" counts towards the score."""
    passed = answer.get("action") == label["action"]
    if label["action"] == "ESCALATE":
        # An escalation must also name the correct missing document.
        passed = passed and answer.get("missing_document") == label["missing_document"]

    return {
        "passed": passed,
        # Reported separately. These two never change "passed".
        # The key must be present: a missing ratio is not the same as a null ratio.
        "ratio_correct": "ratio" in answer and answer["ratio"] == label["ratio"],
        # Sorted, so the order in which clauses are listed does not matter.
        "clauses_correct": sorted(answer.get("clauses", [])) == sorted(label["clauses"]),
    }


def grade_pair(first_grade, second_grade):
    """A pair passes only when both of its tasks pass."""
    return first_grade["passed"] and second_grade["passed"]
