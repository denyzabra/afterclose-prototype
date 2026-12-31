# AfterClose prototype: specification

## Purpose

Show that the AfterClose task format can be built and graded by code. This is an illustrative prototype with two synthetic pairs and one quarter each. The full proposal covers 120 pairs and four to eight quarters per task.

## The situation

A lender checks whether a borrower is inside its debt limit. The agent must choose one action:

- CERTIFY: the ratio is within the limit
- REPORT_BREACH: the ratio is over the limit
- ESCALATE: the file does not contain what is needed to decide

## Files in each case

- agreement.md, amendment_1.md, emails.md: what an agent would read. Some cases have no amendment or email.
- accounts.json: the borrower's figures at the test date.
- terms.json: the same terms, encoded by hand for the solver. An agent must never be shown this file.

labels.json holds the pairs and the expected answers.

## Solver rules, in order

1. If terms.json lists a referenced document that affects a covenant term, and no signed amendment with that id is in the file, return ESCALATE. Give the document id and the clause it affects.
2. Start with the agreement's add-back cap. Apply each signed amendment whose effective date is on or before the test date, oldest first. Ignore unsigned and future amendments.
3. Allowed add-back = the smaller of restructuring costs and (cap x base EBITDA).
4. Covenant EBITDA = base EBITDA + allowed add-back. If it is zero or negative, raise a ValueError and return no action, because the agreement does not say what to do.
5. Ratio = total debt / covenant EBITDA.
6. If the ratio is less than or equal to the maximum, return CERTIFY. Otherwise return REPORT_BREACH.

Clauses: for a calculated answer, list the EBITDA clause, the cap clause, the maximum leverage clause and then any amendment clause applied. For an escalation, list only the clause affected.

## Answer format

    {"action": "CERTIFY", "ratio": "3.92", "clauses": ["1.1", "1.2", "6.1"], "missing_document": null}

The ratio is text with two decimals, rounded half up, or null when escalating.

## Grading

- A task passes when the action is correct. An escalation must also name the correct missing document.
- A pair passes only when both tasks pass. Paired accuracy = pairs passed / all pairs.
- Report separately, without affecting the pass: ratio correct and clauses correct.
- Clause order is ignored when checking whether the clauses are correct.

## Fixed-action policies

Always CERTIFY, always REPORT_BREACH and always ESCALATE. The escalate policy always names "Amendment No. 1", so it gets the best score a fixed policy can. Expected scores:

| Policy | Tasks passed | Pairs passed |
| --- | --- | --- |
| Always CERTIFY | 2 of 4 | 0 of 2 |
| Always REPORT_BREACH | 1 of 4 | 0 of 2 |
| Always ESCALATE | 1 of 4 | 0 of 2 |

## README outline

1. One-sentence summary, then: "Illustrative prototype. All companies and figures are synthetic. No language model has been evaluated."
2. The two pairs in one table
3. How to run it and the real output
4. How grading works
5. Limits: two pairs, one quarter, terms encoded by hand, labels not yet reviewed by a finance expert
6. A note that AI coding tools were used
