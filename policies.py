"""Fixed-action policies: each gives the same answer to every case, unread."""


def fixed_answer(action, missing_document=None):
    """Build an answer that shows no working: no ratio and no clauses."""
    return {
        "action": action,
        "ratio": None,
        "clauses": [],
        "missing_document": missing_document,
    }


POLICIES = {
    "Always CERTIFY": fixed_answer("CERTIFY"),
    "Always REPORT_BREACH": fixed_answer("REPORT_BREACH"),
    # Always names the right document, so it gets the best score a fixed policy can.
    "Always ESCALATE": fixed_answer("ESCALATE", "Amendment No. 1"),
}
