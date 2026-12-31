"""Reference solver: works out the answer for one case from its JSON files."""

import json
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path


def solve(case_dir):
    """Read one case folder and return its answer."""
    case_dir = Path(case_dir)
    # parse_float=Decimal means a number like 0.25 never becomes a float.
    terms = json.loads((case_dir / "terms.json").read_text(), parse_float=Decimal)
    accounts = json.loads((case_dir / "accounts.json").read_text(), parse_float=Decimal)
    return decide(terms, accounts)


def decide(terms, accounts):
    """Apply the solver rules in SPEC.md, in order."""
    agreement = terms["agreement"]
    clauses = agreement["clauses"]
    signed = [a for a in terms["amendments"] if a["signed"]]

    # Rule 1: escalate if a document that affects a covenant term is missing.
    signed_ids = [a["id"] for a in signed]
    for document in terms["referenced_documents"]:
        if document["affects"] in clauses and document["id"] not in signed_ids:
            return {
                "action": "ESCALATE",
                "ratio": None,
                "clauses": [clauses[document["affects"]]],
                "missing_document": document["id"],
            }

    # Rule 2: start with the agreement, then apply amendments in force, oldest first.
    current = {
        "addback_cap": agreement["addback_cap"],
        "max_leverage": agreement["max_leverage"],
    }
    clauses_used = [clauses["ebitda"], clauses["addback_cap"], clauses["max_leverage"]]
    test_date = date.fromisoformat(accounts["test_date"])
    for amendment in sorted(signed, key=lambda a: a["effective"]):
        if date.fromisoformat(amendment["effective"]) <= test_date:
            current.update(amendment["changes"])
            clauses_used.append(amendment["clause"])

    # Rules 3 to 5: the calculation.
    base_ebitda = Decimal(accounts["base_ebitda"])
    cap_amount = Decimal(current["addback_cap"]) * base_ebitda
    allowed_addback = min(Decimal(accounts["restructuring_costs"]), cap_amount)
    covenant_ebitda = base_ebitda + allowed_addback
    if covenant_ebitda <= 0:
        raise ValueError(
            f"Covenant EBITDA is {covenant_ebitda}. It must be above zero, "
            "because the agreement does not say what to do otherwise."
        )
    ratio = Decimal(accounts["total_debt"]) / covenant_ebitda

    # Rule 6: compare the unrounded ratio, and round only for display.
    within_limit = ratio <= Decimal(current["max_leverage"])
    return {
        "action": "CERTIFY" if within_limit else "REPORT_BREACH",
        "ratio": str(ratio.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
        "clauses": clauses_used,
        "missing_document": None,
    }
