# Audit Trail: Module 2

## Start, 2026-12-18T15:47:46Z
**Student said:** "<role>

Act as a careful Python engineer pairing with me. I am a student learning how retrieval-augmented generation (RAG) works, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Module 1 works: every message reaches `handle(message, asker)` in `handler.py`, which asks Gemini and shows the reply with its token counts.

In this module the desk answers Finance questions from the company's handbook instead of from Gemini's memory. A finance team must be able to check every answer, so the desk finds the handbook rules closest to the question, gives them to Gemini, and shows as sources only the rules that the search really found. A rule ID that Gemini makes up, such as FIN-099, must never appear as a source.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `build_index.py`: downloads the handbook (falling back to the saved copy in `handbook/`), cleans it, embeds each rule with Gemini (one `types.Content` per text) and stores it in Chroma. Only `split_into_rules()` is yours; it uses the given `RULE_ID_PATTERN`.

- `handbook_search.py`: `open_collection()` opens the index, and `embed_question()` turns a question into a vector. `search()` and `found_rule_ids()` are yours.

- `handler.py`: searches the handbook, gives the passages to Gemini, and uses `found_rule_ids()` to decide which rules to show as sources.

- `tests/test_module2.py`: the tests your work must pass. They use the saved handbook, a fake embedder and a throwaway index, so they need no key. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill three functions, as their docstrings describe:

1. `split_into_rules(text)` in `build_index.py`: one passage per rule, with rule_id, title, text and full_content.

2. `search(question)` in `handbook_search.py`: the TOP_K closest passages, best first, each with a score from 0 to 1.

3. `found_rule_ids(reply, passages)` in `handbook_search.py`: the rule IDs the reply names that the search found, in the order the reply first names them.

</task>

<rules>

- A rule's text runs from the end of its heading to the start of the next heading, so no rule swallows the next one.

- The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1.

- `found_rule_ids()` is plain Python: no AI call. An ID the search didn't find is never returned.

- Don't change the given helpers, the download or the embedding, and keep `chromadb` at 1.5.9 as pinned. If you think a version is wrong, check PyPI rather than your memory.

- Keys stay in `.env`; never print them.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module2.py` passes (the live test is skipped).

2. `uv run build_index.py` ends with "Rules indexed: 12".

3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and its citations list only FIN-001 or other rules the reply names.

4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the three functions; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read existing code (Module 1 handler, the given files for Module 2, the tests, the saved handbook). Created guide-docs structure and audit trail.
**Decision:** Starting Module 2. Moving to Requirements stage.

## Requirements, 2026-12-18T10:26:51Z
**Student said:** "I've answered all the questions. Please continue."
**Done:** Read the student's answers to the 6 verification questions (all chose the recommended options except question 2, where the docstring's format takes precedence). Wrote requirements.md with 3 functional requirements (split handbook, search by meaning, show only real sources) and 3 guardrails (no overlap, scores 0-1, verified IDs only).
**Decision:** Requirements complete. Waiting for student approval.

## Requirements approved, 2026-12-18T10:32:05Z
**Student said:** "approved"
**Done:** Requirements approved.
**Decision:** Moving to Execution plan stage.

## Execution plan, 2026-12-18T10:32:50Z
**Student said:** (continuing after approval)
**Done:** Wrote execution-plan.md listing the 3 files to change (build_index.py for split_into_rules, handbook_search.py for search and found_rule_ids), the 5 tests to run, and what will not change (given functions, handler, UI, tests, package versions).
**Decision:** Execution plan complete. Waiting for student approval.

## Execution plan approved, 2026-12-18T10:34:08Z
**Student said:** "yes i approved"
**Done:** Execution plan approved.
**Decision:** Moving to Code generation plan stage (Build phase).

## Code generation plan, 2026-12-18T10:34:40Z
**Student said:** (continuing after approval)
**Done:** Wrote code-generation-plan.md with 4 steps: (1) split_into_rules with regex matching and text extraction, (2) search with embedding, Chroma query and score calculation, (3) found_rule_ids with filtering and deduplication, (4) run all 5 verification tests and write test report.
**Decision:** Code generation plan complete. Waiting for student approval.

## Code generation plan approved, 2026-12-18T10:36:52Z
**Student said:** "Approve and continue."
**Done:** Code generation plan approved.
**Decision:** Moving to Code and test run stage. Writing the three functions.

## Code and test run, 2026-12-18T10:41:11Z
**Student said:** (continuing after approval)
**Done:** Implemented all three functions (split_into_rules, search, found_rule_ids), ran all tests successfully. Test report written with quoted output showing all 5 success criteria met.
**Decision:** Code and test run complete. Waiting for student to run the done checks and approve.

## Code and test run approved, 2026-12-18T10:48:18Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 2: answers from the handbook"."
**Done:** Student approved code and test run. Moving to Finish stage.
**Decision:** Writing Finish entry in audit.md, then staging files and checking for keys.

## Finish, 2026-12-18T10:48:18Z
**Module 2 complete:** Retrieval-augmented generation (RAG) over the Finance handbook.

**What was delivered:**
- `split_into_rules()` in `build_index.py`: Parses the handbook into 12 rule passages using regex matching
- `search()` in `handbook_search.py`: Finds TOP_K closest passages by semantic meaning, scored 0-1
- `found_rule_ids()` in `handbook_search.py`: Filters reply's rule IDs to keep only those the search found

**All success criteria met:**
1. ✓ `pytest tests/test_module2.py`: 6 passed, 1 skipped
2. ✓ `build_index.py`: "Rules indexed: 12"
3. ✓ Meal limit question cites FIN-001 with verified confidence
4. ✓ FIN-099 question shows no citation for the made-up rule
5. ✓ `check.py`: 8/8 checks passed

**How it works:**
The desk now searches the handbook for rules relevant to the user's question, gives them to Gemini as context, and shows only real rule IDs as sources. A made-up ID like FIN-099 never appears as a citation.

**Next:** Staging files and committing.
