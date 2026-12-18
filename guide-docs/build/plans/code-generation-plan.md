# Code Generation Plan: Module 2

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer()` to get matches with positions
- [x] For each match, extract rule_id (group 1) and title (group 2)
- [x] Extract text from the end of the heading to the start of the next heading (or end of document)
- [x] Strip leading/trailing whitespace from text
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with rule_id, title, text, full_content
- [x] Run `pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` to verify 12 rules
- [x] Run `pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text` to verify FIN-001 structure

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the query vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query the collection with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract results: ids, distances, metadatas from the query response
- [x] For each result, build a passage dict with rule_id, title, text, source from metadata
- [x] Calculate score as `max(0.0, min(1.0, 1.0 - distance))`
- [x] Return list of passages (already sorted best-first by Chroma)
- [x] Run `pytest tests/test_module2.py::test_the_closest_rule_comes_first` to verify ordering
- [x] Run `pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields` to verify structure

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Extract all rule IDs that the search found into a set: `{p["rule_id"] for p in passages}`
- [x] Find all rule IDs mentioned in the reply using `RULE_ID.findall(reply)`
- [x] Keep only IDs that appear in the found set
- [x] Preserve order: use a list comprehension or loop to maintain first-mention order
- [x] Remove duplicates while preserving order (track seen IDs)
- [x] Return the filtered list
- [x] Run `pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` to verify filtering
- [x] Run `pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source` to verify integration

## Step 4: Run all tests and verification
- [x] Run `uv run pytest tests/test_module2.py` - all tests pass
- [x] Run `uv run build_index.py` - verify "Rules indexed: 12"
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` - verify FIN-001 citation
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012` - verify no FIN-099 citation
- [x] Run `uv run check.py` - all checks pass
- [x] Write test report with quoted output
