# Requirements: Module 2 - RAG over the Finance Handbook

## Goal

Enable the FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk searches the handbook for relevant rules, gives them to Gemini as context, and shows only real sources—never made-up rule IDs.

## Functional Requirements

### FR1: Split handbook into searchable passages
The handbook must be split into 12 individual rule passages, one per rule. Each passage contains the rule's ID (e.g., FIN-001), title (e.g., Meals), text (the rule's content), and full_content (what gets embedded: `"{rule_id} {title}\n\n{text}"`).

**How it's tested:** `test_the_handbook_splits_into_its_12_rules()` checks that splitting produces exactly 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text()` verifies that FIN-001 has the title "Meals", contains "2,500" in its text, and does not contain "FIN-003" (the next rule).

### FR2: Find the closest passages by meaning
When a user asks a question, the system searches the embedded handbook and returns the TOP_K (5) passages most similar to the question by semantic meaning, using cosine similarity. Each passage includes its score: 0.0 (completely different) to 1.0 (identical meaning).

**How it's tested:** `test_the_closest_rule_comes_first()` uses a fake embedder that makes the question vector point at FIN-003, and checks that FIN-003 comes first with a score above 0.99. `test_passages_are_best_first_with_all_their_fields()` verifies passages are sorted best-first, all scores are between 0 and 1, and each passage has rule_id, title, text, source, and score.

### FR3: Show only real sources
The reply may mention rule IDs (like FIN-001, FIN-099). Only rule IDs that the search actually found are returned as sources, in the order the reply first mentions them. A made-up rule ID like FIN-099 never appears as a source.

**How it's tested:** `test_only_rule_ids_the_search_found_are_kept()` gives a reply mentioning FIN-099 and FIN-001, with only FIN-001 in the search results, and checks that only FIN-001 is returned. `test_a_made_up_rule_is_never_shown_as_a_source()` runs a full handler call where Gemini's reply mentions both FIN-001 (found) and FIN-099 (not found), and verifies only FIN-001 appears in citations.

## Guardrails

### G1: No rule swallows another
When splitting the handbook, each rule's text must stop at the next rule's heading. The splitting logic uses regex to find rule headings and must extract text from the end of one heading to the start of the next.

**Enforcement:** The `RULE_ID_PATTERN` regex finds all rule headings. The splitting function extracts text between consecutive matches, ensuring no overlap.

### G2: Scores stay in valid range
Search scores must be between 0.0 and 1.0. Cosine distance from Chroma is typically 0 to 2, so the score calculation clamps: `max(0.0, min(1.0, 1.0 - distance))`.

**Enforcement:** The score formula includes explicit clamping with `max()` and `min()`.

### G3: Only verified IDs are sources
A rule ID that wasn't in the search results is never returned, even if Gemini mentions it. This prevents hallucinated sources from being shown to users.

**Enforcement:** `found_rule_ids()` filters the reply's rule IDs against the passages' rule IDs, keeping only matches.

## Summary

This module adds retrieval-augmented generation (RAG) to FinnacleDesk. Three functions are filled: `split_into_rules()` parses the handbook into 12 passages, `search()` finds the 5 most relevant passages using embeddings and cosine similarity, and `found_rule_ids()` filters the reply's rule IDs to show only real sources. The Finance team can trust that every citation came from an actual handbook rule, not from Gemini's imagination.

**Word count:** 298 words
