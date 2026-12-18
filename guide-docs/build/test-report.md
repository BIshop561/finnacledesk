# Test Report: Module 2

## Summary
All three functions implemented successfully. All tests pass, the index builds with 12 rules, and citations work correctly.

## Test 1: Unit tests
**Command:** `uv run pytest tests/test_module2.py -v`

**Output:**
```
============================================== test session starts ==============================================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\Lenovo\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items                                                                                               collected 7 items                                                                                                
tests\test_module2.py ......s                                                                              [100%]
========================================= 6 passed, 1 skipped in 1.48s ==========================================
```

**Result:** ✓ PASS - All 6 tests pass, 1 skipped (live test)

## Test 2: Build index
**Command:** `uv run build_index.py`

**Final output:**
```
2026-12-18 16:09:58,998 - __main__ - INFO -   - Rules indexed: 12
```

**Result:** ✓ PASS - Ends with "Rules indexed: 12"

## Test 3: Meal limit question
**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Citation output:**
```json
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "text": "A meal for FinWorks staff only, during business travel or a working day spent on client work, up to your grade's limit per meal (the whole bill):\n\n* Grade 1: ₹1,500  \n* Grade 2: ₹2,000  \n* Grade 3: ₹2,500\n\nYour grade is set out in HR-017. If a client eats with you, it is client entertainment (FIN-007), not a meal.",
      "source": "FinWorks Finance Policy",
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
```

**Result:** ✓ PASS - FIN-001 is cited with verified confidence

## Test 4: Made-up rule FIN-099
**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Reply:**
```
"The provided handbook passages do not contain a rule with the ID FIN-099. If you have questions regarding rules not covered in the handbook, please ask the Finance team."
```

**Citation output:**
```json
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
```

**Result:** ✓ PASS - No "citations" field in response, confidence is "unsure" because no rule was cited

## Test 5: Code quality checks
**Command:** `uv run check.py`

**Final output:**
```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Result:** ✓ PASS - All 8 checks pass

## Implementation notes

**How `split_into_rules()` works:**
- Uses `RULE_ID_PATTERN.finditer()` to find all rule headings with their positions in the text
- For each heading, extracts the rule_id (group 1) and title (group 2) from the regex match
- Gets the text from the end of the heading to the start of the next heading (or end of document)
- Strips whitespace and builds `full_content` as `f"{rule_id} {title}\n\n{text}"`
- Returns a list of dicts in handbook order

**How `search()` works:**
- Calls `embed_question()` to convert the question into a vector using Gemini's embedding model
- Opens the Chroma collection with `open_collection()`
- Queries for the TOP_K (5) closest passages using cosine similarity
- For each result, extracts metadata and calculates score as `max(0.0, min(1.0, 1.0 - distance))`
- Returns passages already sorted best-first by Chroma

**How `found_rule_ids()` works:**
- Creates a set of rule IDs that the search actually found: `{p["rule_id"] for p in passages}`
- Finds all rule IDs in Gemini's reply using `RULE_ID.findall(reply)` (regex `\b[A-Z]+-\d{3}\b`)
- Keeps only IDs that appear in both the reply and the search results
- Preserves the order from the reply (first mention first) and removes duplicates
- Returns the filtered list

This ensures that made-up rule IDs like FIN-099 never appear as sources.
