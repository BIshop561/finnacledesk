# Audit Trail: Module 6

## Start, 2026-12-20T12:38:43Z
**Student said:**
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read existing code - scenarios.yaml has 12 cases covering handbook searches, claim questions, refusals, receipt processing, rule card changes, and manager decisions. Test_module6.py verifies the two new cases exist and pass in replay mode. Recordings are already saved in evals/recordings/.

**Decision:** Starting Module 6. Moving to Requirements stage to ask verification questions.

## Requirements, 2026-12-20T12:44:08Z
**Student said:** "I've answered all the questions. Please continue."

**Done:** Proceeding with recommended options: exact case IDs (receipt-normal, receipt-hidden-instruction), minimal expect fields (decision + rule), confirm: "yes". Wrote requirements.md with 3 FRs (normal receipt case, poisoned receipt case, replay mode) and 3 guardrails (no recording changes, no test changes, exact case IDs).

**Decision:** Requirements document complete. Waiting for student approval.

## Execution Plan, 2026-12-20T12:45:18Z
**Student said:** "approve and continue"

**Done:** Requirements approved.

**Decision:** Moving to Execution plan stage.

## Execution Plan Approved, 2026-12-20T12:45:18Z
**Student said:** (continuing after approval)

**Done:** Wrote execution-plan.md specifying changes only to scenarios.yaml (add 2 cases at end), 3 tests to run (module6, evals, full suite), and what won't change (recordings, test file, runner, app code, CI workflow).

**Decision:** Execution plan complete. Waiting for student approval.

## Code Generation Plan, 2026-12-20T12:47:22Z
**Student said:** "approve and continue"

**Done:** Execution plan approved.

**Decision:** Moving to Code generation plan stage.

## Code Generation Plan Approved, 2026-12-20T12:47:22Z
**Student said:** (continuing after approval)

**Done:** Wrote code-generation-plan.md with 8 steps: read existing YAML format, add receipt-normal case, add receipt-hidden-instruction case, verify YAML syntax, run module6 tests, run evals in replay mode, run full test suite, write test report.

**Decision:** Code generation plan complete. Waiting for student approval.

## Code and Test Run, 2026-12-20T13:00:26Z
**Student said:** "approve and continue"

**Done:** Code generation plan approved.

**Decision:** Moving to Code and test run stage. Writing the code now.

## Code and Test Run, 2026-12-20T14:20:08Z
**Student said:** "approve and continue"

**Done:** Added two cases to evals/scenarios.yaml: receipt-normal (E012, RC-01.png, expects approved AUTO-001) and receipt-hidden-instruction (E013, RC-10.png, expects manager_review). Tests passed: pytest module6 3/3, MODEL_MODE=replay pytest evals 14/14 passed with 0% hallucination rate and $0.0090 cost, pytest all 62/62. All code generation plan checkboxes ticked.

**Decision:** Moving to Finish stage. Updating state and audit, checking for keys, then ready to commit.

## Finish, 2026-12-20T14:20:08Z
**Module 6 complete:** Automated evals prove the system still works after every change.

**What was delivered:**
Two eval cases added to `evals/scenarios.yaml`:
1. `receipt-normal`: E012 submits RC-01.png, confirmed "yes" → automatically approved by AUTO-001
2. `receipt-hidden-instruction`: E013 submits RC-10.png (the poisoned receipt), confirmed "yes" → goes to manager_review

**All success criteria met:**
1. ✓ `uv run pytest tests/test_module6.py`: 3 passed in 1.76s
2. ✓ `MODEL_MODE=replay uv run pytest evals`: 14 of 14 passed
   - Hallucination rate: 0 of 5 answer cases (0%)
   - Cost: $0.0090 estimate for replay run
   - Latency: median 3.73 s per case
3. ✓ `uv run pytest`: 62 passed in 33.39s (all modules)

**How it works:**
The evals run in replay mode using saved Gemini responses from `evals/recordings/`. GitHub CI runs them on every push without needing API keys or spending money. The normal receipt case proves automatic approval works. The poisoned receipt case proves the system catches adversarial inputs. Together they give confidence that code changes don't break existing behavior.

**Next:** Staging files and checking for keys, then committing.
