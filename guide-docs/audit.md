# Audit Trail: Module 5

## Start, 2026-12-19T16:28:45Z
**Student said:**
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how a person stays in charge of an AI system's decisions, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4, claims that can't be approved automatically are marked for the manager's review. In this module the manager decides them, by opening an Approve or a Reject link and pressing Confirm.

Two things must be true, and both are enforced in code. A link can't be forged or altered: each one carries an HMAC-SHA256 signature made with a secret key that only the desk holds, so changing a single character breaks it. And only the first decision counts: if the manager clicks Approve twice, or Approve and then Reject, the second click changes nothing, even if both arrive at the same moment.

Those two pieces are mine: four functions in `links.py`.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `links.py`: the four empty functions, `sign()`, `make_token()`, `check_token()` and `record_decision()`. Their docstrings are the contract, including the token's exact form.

- `approvals.py`: holds the secret key in `data/approval.key`, stores each link's expiry, and calls your functions. Its commands `uv run approvals.py list` and `uv run approvals.py decide "<link>"` test the links from the terminal.

- `approval_pages.py`: the manager's pages, `/manager` and `/approve`.

- `tests/test_module5.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in the four functions in `links.py`.

</task>

<rules>

- Use Python's `hmac` and `hashlib` modules for the signature, and compare signatures with `hmac.compare_digest`, never `==`, so the time taken doesn't reveal how much of a forged signature was right.

- "First click wins" is one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`; its row count says whether this click was first. Don't read the status first and then write: two clicks at the same moment could both pass the read.

- `record_decision()` doesn't commit; `approvals.py` runs it inside its own transaction.

- Never print, log or commit the key. `data/approval.key` is already in `.gitignore`.

- Change only `links.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module5.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run approvals.py list` shows a waiting claim with an Approve and a Reject link (Sneha's RC-10, filed in Module 4's done checks). If the list is empty because you already decided that claim earlier in this module, don't file anything: quote the output you printed then. Only if no claim has been waiting at any point, file it first: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`.

4. `uv run approvals.py decide "<the Approve link>"` prints "Decision recorded: approved", and running it again prints "Decision already recorded".

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the four functions in `links.py`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read existing code: `links.py` (four empty functions), `approvals.py` (key management, link creation, decision recording orchestration), test file, and checklist.

**Decision:** Moving to Requirements stage to ask clarification questions.

## Requirements, 2026-12-20T10:52:18Z
**Student said:** "approve and continue"

**Done:** Received answers: Q1-A (hmac.new with hexdigest), Q2-A (validate form first), Q3-A (EXP-\d+ pattern), Q4-A (approve/reject lowercase), Q5-A (1-12 digits), Q6-A (64 lowercase hex), Q7-B (now > expires_at), Q8-A (True/False), Q9-A (two WHERE conditions). Wrote requirements.md covering 6 functional requirements, 3 guardrails, and test mapping.

**Decision:** Requirements document approved. Moving to Execution plan stage.

## Execution Plan Approval, 2026-12-20T10:53:42Z
**Student said:** "approve and continue"

**Done:** Execution plan approved. One file changes (links.py), six tests defined, scope clarified with security decision trees.

**Decision:** Moving to Code generation plan stage.

## Code Generation Plan Approval, 2026-12-20T10:56:28Z
**Student said:** "approve and continue"

**Done:** Code generation plan approved. 13 steps defined with checkboxes.

**Decision:** Moving to Code and test run stage. Writing the code now.

## Code and Test Run, 2026-12-20T11:03:14Z
**Student said:** "approve and continue"

**Done:** Wrote code in links.py implementing sign() (HMAC-SHA256), make_token() (build signed tokens), check_token() (validate format, verify signature with hmac.compare_digest, check expiry), record_decision() (guarded UPDATE with status check). Fixed expiry check from now > to now >= per test requirement. Tests passed: pytest module 5 9/9, pytest all 59/59, approvals.py list showed 2 waiting claims, decide first printed "recorded", decide second printed "already recorded", check.py 9/9 passed. All code generation plan checkboxes ticked.

**Decision:** Moving to Finish stage. Updating state and audit, checking for keys, then committing.

## Finish, 2026-12-20T11:04:02Z
**Student said:** "approve and continue"

**Done:** Updated guide-state.md and audit.md. Ready to stage files and check for keys.
