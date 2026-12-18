# Execution Plan: Module 2

## Files to change

### 1. `build_index.py` - Fill `split_into_rules()`
Add the function body to parse the cleaned handbook text into 12 rule passages. Use the given `RULE_ID_PATTERN` to find headings, extract text between consecutive headings, and build the dict for each rule.

### 2. `handbook_search.py` - Fill `search()`
Add the function body to embed the question, query the Chroma collection for the TOP_K closest passages, calculate scores (1 minus cosine distance, clamped), and return passages with all required fields.

### 3. `handbook_search.py` - Fill `found_rule_ids()`
Add the function body to find all rule IDs in the reply using the `RULE_ID` regex, filter to keep only IDs that appear in the passages, and return them in the order the reply first mentions them (deduplicated).

## Tests to run

1. **`uv run pytest tests/test_module2.py`** - All 7 tests must pass (the live test is skipped by default)
2. **`uv run build_index.py`** - Must complete with "Rules indexed: 12"
3. **`uv run ask.py "What is my meal limit?" --as E012`** - Must cite FIN-001
4. **`uv run ask.py "What does rule FIN-099 say?" --as E012`** - Must show no citation for FIN-099
5. **`uv run check.py`** - All checks must pass

## What I will not do

- Change any given functions: `download_handbook()`, `clean_markdown()`, `embed_passages()`, `build_index()` in `build_index.py`
- Change `open_collection()` or `embed_question()` in `handbook_search.py`
- Change `handler.py`, `main.py`, `ui/` or any other files outside the three functions
- Change the locked test file `tests/test_module2.py`
- Add extra features beyond the three required functions
- Change package versions (chromadb stays at 1.5.9)

## Delivery

This module has one deliverable: three working functions that pass all tests. The handbook splits into 12 rules, the search finds relevant passages by meaning, and only real rule IDs are shown as sources.
