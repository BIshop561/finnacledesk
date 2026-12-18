# Requirement Verification Questions: Module 2

## 1. Rule text boundaries
When splitting the handbook into rules, should the rule's text include:
- A. Only the paragraph(s) under its heading, stopping before the next `###` heading (recommended)
- B. Everything from its heading to the next heading, including blank lines
- C. The text plus any bullet lists or quoted sections under it
- D. Other (please describe)

**Why A is recommended:** The tests check that FIN-001's text has "2,500" (from its list) but not "FIN-003" (the next rule). That means the text runs from after the heading line to just before the next `###` heading, with leading and trailing whitespace trimmed.

[Answer]: A

---

## 2. Full content format
The `full_content` field that gets embedded should be:
- A. `"{rule_id} {title}\n\n{text}"` with two newlines between (recommended)
- B. `"{rule_id} - {title}\n{text}"` with one newline
- C. Just the text, without the ID or title
- D. Other (please describe)

**Why A is recommended:** The docstring says `f"{rule_id} {title}\n\n{text}"`. Gemini will see this content when it embeds the rule and when the desk searches.

[Answer]: B

---

## 3. Passage score calculation
The score (how close a passage is to the question) should be:
- A. `max(0.0, min(1.0, 1.0 - distance))` where distance is what Chroma returns (recommended)
- B. `1.0 - distance` without clamping
- C. The raw distance from Chroma
- D. Other (please describe)

**Why A is recommended:** The task says "1 minus the cosine distance, kept between 0 and 1". Cosine distance is normally between 0 and 2, so clamping ensures the score stays in [0, 1].

[Answer]: A

---

## 4. Found rule IDs order
When the reply mentions multiple rule IDs, the returned list should be:
- A. In the order the reply first mentions them (recommended)
- B. In the order they appear in the passages (by search rank)
- C. Sorted alphabetically
- D. Other (please describe)

**Why A is recommended:** The docstring says "in the order the reply first names them". This matches how citations are shown to the user: the first rule the reply talks about comes first.

[Answer]:A

---

## 5. Duplicate rule IDs in reply
If the reply mentions the same rule ID twice (e.g., "FIN-001 says X. Also FIN-001 covers Y."), should the returned list:
- A. Include it only once (recommended)
- B. Include it twice
- C. Count how many times it appears
- D. Other (please describe)

**Why A is recommended:** The function returns "the rule IDs", and citations are typically shown once per unique source. The test shows one reply mentioning FIN-001 twice but expecting it once in the result.

[Answer]:A

---

## 6. Rule ID pattern matching
When finding rule IDs in the reply, should the function:
- A. Use `RULE_ID` regex pattern defined in `handbook_search.py`: `\b[A-Z]+-\d{3}\b` (recommended)
- B. Use `RULE_ID_PATTERN` from `build_index.py`
- C. Look for any word with the format "LETTERS-DIGITS"
- D. Other (please describe)

**Why A is recommended:** `handbook_search.py` already defines `RULE_ID = re.compile(r"\b[A-Z]+-\d{3}\b")` for this purpose, and word boundaries prevent false matches in URLs or other text.

[Answer]:A

---

## Assumptions

I'm making these assumptions based on the given code and tests:

1. **The handbook format is stable:** Each rule starts with `### **RULE-ID Title**` as the `RULE_ID_PATTERN` expects.

2. **Chroma returns cosine distance:** The collection uses `"hnsw:space": "cosine"` metadata, so the distance metric is cosine distance (0 = identical, 2 = opposite).

3. **TOP_K is enough:** `TOP_K = 5` passages are enough context for Gemini to answer most Finance questions.

4. **Case-sensitive rule IDs:** Rule IDs are always uppercase (FIN-001, AUTO-001, etc.), never lowercase.

5. **No nested or malformed rule IDs:** The handbook is well-formed; there are no headings like "### FIN-001 and FIN-002" or missing rule IDs.

6. **Empty reply is valid:** If Gemini's reply mentions no rule IDs, `found_rule_ids()` returns an empty list (not an error).

Please review the questions above and fill in your answers after each `[Answer]:` line.
