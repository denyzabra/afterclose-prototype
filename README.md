# AfterClose prototype

AfterClose tests whether an AI agent can check a borrower's debt limit correctly, using pairs of near-identical cases that need different actions.

**Illustrative prototype. All companies and figures are synthetic. No language model has been evaluated.**

For each case, the correct action is one of three:

- `CERTIFY`: the debt ratio is within the limit
- `REPORT_BREACH`: the debt ratio is over the limit
- `ESCALATE`: a document needed to decide is missing

## The two pairs

The borrower's figures and the 4.00 limit are the same in all four cases. Only the documents change.

| Pair | Case | What is in the file | Correct action | Ratio |
| --- | --- | --- | --- | --- |
| 1 | `pair1_a` | Agreement only, 25% add-back cap | CERTIFY | 3.92 |
| 1 | `pair1_b` | A signed amendment cuts the cap to 20% | REPORT_BREACH | 4.08 |
| 2 | `pair2_a` | An email mentions an amendment, which is in the file and keeps the cap at 25% | CERTIFY | 3.92 |
| 2 | `pair2_b` | The same email, but the amendment is missing | ESCALATE | none |

The add-back cap limits how much restructuring cost can be added to earnings. A lower cap means lower earnings and a higher ratio.

## How to run it

You need Python 3.11 or newer. Run these commands from the project folder, on macOS or Linux. If your Python has another name, such as `python3.12`, use that in the first line.

```
python3.11 -m venv .venv
.venv/bin/python -m pip install pytest
.venv/bin/python run.py
.venv/bin/python -m pytest
```

On Windows, use `py -3.11 -m venv .venv` for the first line, then `.venv\Scripts\python` in place of `.venv/bin/python`.

Output of `run.py`:

```
Policy                         Tasks passed   Pairs passed
Reference solver (self-check)  4 of 4         2 of 2
Always CERTIFY                 2 of 4         0 of 2
Always REPORT_BREACH           1 of 4         0 of 2
Always ESCALATE                1 of 4         0 of 2
```

Test result: 26 passed.

The solver row is a self-check. It shows that the code matches the labels, not how an AI agent would perform. The solver reads `terms.json`, where the terms are already encoded. An agent would have to read the documents and must never be shown that file.

## How grading works

- A task passes when the action is correct. An escalation must also name the correct missing document.
- A pair passes only when both of its tasks pass. The two tasks need different actions, so giving the same answer every time passes no pairs.
- The grader also checks the ratio and the clauses, but these do not affect the pass and are not in the table. Clause order is ignored.

The full rules are in [SPEC.md](SPEC.md).

## Limits

- There are only two pairs, and each covers one quarter.
- The terms were encoded by hand.
- The labels have not yet been reviewed by a finance expert.
- A ratio just over 4.00, such as 4.003, displays as "4.00" but is still a breach, because the decision uses the unrounded value.
- Zero or negative covenant EBITDA (the earnings figure in the ratio) raises an error, because the agreement does not say what to do.

## Use of AI tools

AI coding tools were used to build this prototype.
