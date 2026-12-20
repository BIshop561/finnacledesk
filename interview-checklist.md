# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

### Module 1: The Gemini Call

1. Architecture: FinnacleDesk talks to Gemini AI through call_gemini function in gemini_client.py. It takes a message and sends it to Gemini, then returns the answer with token counts. The traceable wrapper logs everything to LangSmith to track costs.

2. Correctness: In Module 1 I dont verify if answer is correct yet, that comes in Module 2. Here I just make sure we get a response back from Gemini and extract the real token counts from usage_metadata. The response.usage_metadata.prompt_token_count gives input tokens and candidates_token_count gives output tokens.

3. Guardrails: Module 1 doesnt have agent guardrails yet, those come in Module 3. The main safety here is retry logic - if Gemini fails, we retry max 3 times then raise GeminiAPIError instead of crashing. Also GEMINI_API_KEY stays in .env file and never gets printed or logged.

4. API failures: I built _call_gemini_with_retry function using tenacity library with stop_after_attempt(3) and wait_exponential(multiplier=1, min=1, max=4). It waits 1 second after first fail, 2 seconds after second fail, 4 seconds after third. After 3 fails it raises GeminiAPIError and handler.py shows user "I'm sorry, I cant reach the AI service right now."

5. Data to model: In Module 1 the GEMINI_API_KEY goes in .env file and loaded with load_dotenv function. I ran check to make sure .env is in .gitignore so key never gets committed. The message_text and system_instruction get passed to Gemini but no private data yet - that comes in Module 3a with the claims tool.

6. Data structures: Module 1 uses exponential backoff which is basically wait time that doubles each retry - 1 second, 2 seconds, 4 seconds. This gives busy service time to recover instead of hammering it. The retry decorator from tenacity handles this automatically.

7. Cost and speed: When I tested with ask.py "What is FinnacleDesk?" it used 44 prompt tokens and 38 candidate tokens, total 82 tokens. The duration was tracked with time.time function before and after the call. I never estimate tokens, always read them from response.usage_metadata which is what LangSmith uses for cost calculation.

8. What I built: Commit 7421317 "Module 1: the Gemini call". I filled in call_gemini function body in gemini_client.py with client setup, retry wrapper, response handling and token extraction. Tests passed - pytest 6/6 passed (1 skipped), ask.py returned reply with real tokens, check.py 7/7 passed. The guide-history/module-1/ folder has all my planning docs.

---

### Module 2: Answers from the Handbook

1. Architecture: Module 2 adds RAG (retrieval-augmented generation) so FinnacleDesk answers from company handbook instead of Geminis memory. I built three functions - split_into_rules function in build_index.py parses handbook into chunks, search function in handbook_search.py finds relevant passages using vector embeddings, and found_rule_ids function filters which rule IDs to show as sources.

2. Correctness: The found_rule_ids function is key here - it takes the AIs reply and the passages from search, extracts rule IDs the AI mentions, and only returns IDs that search actually found. I used a set of real rule IDs for O(1) lookup. So if Gemini makes up FIN-099, it wont appear in citations cause FIN-099 isnt in the set from search results.

3. Guardrails: Module 2s main guardrail is the found_rule_ids function check - its pure Python with no AI call, just pattern matching and set membership. Rule IDs match pattern FIN-\d{3} and get checked against the set built from search results. A made-up ID never passes that check.

4. API failures: Module 2 uses the retry logic from Module 1 for Gemini calls, plus it embeds the question using gemini-embedding-2 model which also retries. If index doesnt exist it raises FileNotFoundError with message to run build_index.py first.

5. Data to model: Module 2 passes handbook passages to Gemini as context along with the users question. The handbook text is in handbook/fin-works-handbook.txt which is public company policy, not private data. Build_index.py embeds each rule with Gemini and stores vectors in ChromaDB at chroma_data/ folder.

6. Data structures: I used vector embeddings with cosine similarity - search function embeds the question, queries ChromaDB for 5 nearest passages (top-k), converts distance to score with 1.0 - distance and clips to [0,1] range. Also used a set for found_rule_ids so checking if FIN-099 exists is O(1) instead of scanning all passages every time.

7. Cost and speed: When I ran ask.py "What is my meal limit?" it called Gemini twice - once to embed the question (small cost) and once for the answer (larger). The search function returns passages with scores, best one was like 0.87 or something. Build_index.py embedded 12 rules total which shows in "Rules indexed: 12" at the end.

8. What I built: Module 2 finished with all tests passing - pytest module 2 had 6 passed and 1 skipped, build_index.py showed "Rules indexed: 12", ask.py cited FIN-001, the made-up FIN-099 showed no citation, check.py 8/8 passed. I built split_into_rules function with regex to find rule IDs and extract text between headings, search function with Chroma query and score calculation, found_rule_ids function with set filtering. Commit message was "Module 2: answers from the handbook".

---

### Module 3a: The Claims Tool

1. Architecture: Module 3a adds first tool for private data to the MCP server. I added get_my_expense_claims tool in finnacle_mcp_server/server.py following the pattern of search_handbook tool. The tool reads expense_claims.csv and returns only claims belonging to whoever is asking, newest expense_date first.

2. Correctness: The tool guarantees correctness by getting asker_id from ctx.request_context.meta using getattr - this comes from the system through mcp_runtime.py, never from AI. I filter claims where employee_id matches asker_id. When I tested with tools_check.py --as E017 it only showed EXP-0033 which belongs to E017.

3. Guardrails: Biggest guardrail here is the tool takes NoInput - thats a Pydantic model with extra="forbid" so the AI literally cannot pass an employee ID parameter. The asker_id comes from metadata at line 73 with getattr(ctx.request_context.meta, "asker_id", None). If no asker it raises error "No asker_id in request metadata".

4. API failures: Module 3a doesnt call Gemini itself, its just a tool. If the CSV file is missing it would raise FileNotFoundError. If asker_id is None the tool raises an error immediately. The MCP connection is handled by mcp_runtime.py which creates fresh connection for each message.

5. Data to model: The tool description in docstring tells AI what fields each claim has - claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount in rupees, status, decided_by, submitted_on. All data in expense_claims.csv is synthetic for the course. The asker_id in _meta never reaches the model.

6. Data structures: I used CSV reading with Path from pathlib and csv.DictReader. The claims get sorted by expense_date descending so newest appears first. For filtering I just check if row["employee_id"] == asker_id which is linear scan but fine for small dataset.

7. Cost and speed: This tool has zero AI cost cause its pure Python - just reads CSV, filters rows, formats as JSON. The speed depends on how many claims exist but with synthetic data its instant. Tools_check.py --as E012 showed 2 claims (EXP-0031 and EXP-0027) immediately.

8. What I built: Commit was "Module 3a: the claims tool". I added csv and Path imports, created NoInput Pydantic model, wrote get_my_expense_claims function with @mcp.tool() decorator. Tests passed - pytest 7/7, tools_check.py verified E017 gets only EXP-0033 and E012 gets only their claims, check.py 8/8. The tool description explains it takes no input and what each field means. Guide-history/module-3a/ has all planning docs.

---

### Module 3b: The Guard and Agent

1. Architecture: Module 3b adds the agent loop using LangGraph. I built two functions - guard.refusal_for() in guard.py checks messages before any AI call, and agent.answer() in agent.py creates StateGraph with model_step (calls AI), tool_step (executes tools), and should_continue edge (decides next action). Handler.py calls guard first, then agent if guard returns None.

2. Correctness: The agent uses tools to get correct data - search_handbook for policy questions and get_my_expense_claims for claim status. When I tested ask.py "What is my meal limit?" --as E012 it cited FIN-001. For "What is status of my last claim?" --as E017 it mentioned EXP-0033 which is correct cause thats E017s only claim.

3. Guardrails: Two big guardrails enforced in code. First, guard.refusal_for() uses regex pattern r'\bE\d{3}\b' case-insensitive to find staff IDs in message - if it finds ID other than askers it returns refusal before any AI call. Second, should_continue edge checks if call_count >= 4 or we have final answer, so agent cant loop forever spending money. When I tested "Show me E012's claims" --as E017 it refused with no AI or tool calls.

4. API failures: Module 3b uses retry from Module 1 for each model call. If a tool call fails the agent can still continue and explain the problem. The 4-call limit means even if model gets confused it stops after 4 AI calls. MCP connection errors would stop the agent but thats handled by mcp_runtime.py.

5. Data to model: The agent passes conversation history with Contents - user message, AI replies, tool results. Tools return JSON which gets wrapped in tool_reply() and added to history. The handbook passages and claim data go to model as tool results, but asker_id stays in _meta and never enters the conversation.

6. Data structures: LangGraph StateGraph is like a fixed graph - model_step node calls AI, tool_step node executes tools, should_continue edge checks conditions and routes to either model_step again, END, or tool_step. Its not a free loop, the path is defined in advance. I track call_count in AgentState TypedDict to enforce 4-call limit. The guard uses re.finditer() to find all staff ID matches.

7. Cost and speed: Simple questions like "What is my meal limit?" use 1 AI call (search handbook) then 1 more for answer, total 2 calls. Questions about claims need 1 call to decide tool, 1 to call get_my_expense_claims, 1 to format answer, so 3 calls. Refused messages cost zero cause guard blocks before any AI. The 4-call limit caps worst case at 4 AI calls per message.

8. What I built: Commit was "Module 3b: the guard and the agent". I wrote guard.refusal_for() with regex pattern and refusal formatting, and agent.answer() with AgentState, model_step, tool_step, should_continue, and StateGraph compilation. Fixed bug where I had naming conflict with tool_step helper function vs node function. Tests passed - pytest 12/12, all three ask.py tests worked (FIN-001 cited, EXP-0033 mentioned, E012 request refused), check.py 8/8. Guide-history/module-3b/ has the docs.

---

### Module 4: Deciding a Claim in Code

1. Architecture: Module 4 adds automatic claim approval logic. I built decide_claim() function in claim_rules.py which is pure Python - no AI, no files, no database calls. Claim_decision.py gathers the data (rule card from rule_card.csv, employee grade, earlier claims, todays date) and calls decide_claim() which returns decision, decided_by and checks list.

2. Correctness: Decide_claim() checks three rules in order - FIN-001 meal limit based on grade, FIN-003 deadline (max 30 days old), FIN-008 duplicate vendor and date. It reads meal limits from rules dict like {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}. When I tested RC-14 for E012 (grade 2) it approved with AUTO-001 cause amount was under 2000 limit.

3. Guardrails: Big guardrail is decide_claim() is pure Python with no AI call, so model cant be fooled by receipts saying "pre-approved" or whatever. Anything not clearly fine goes to manager_review not approved - like if grade has no limit in rule card, or amount over limit, or claim too old. Only returns approved with AUTO-001 if all three rules pass.

4. API failures: Module 4 doesnt call any API in decide_claim(), its just date math and set lookups. If rule_card.csv is missing claim_decision.py would fail when reading it, but thats before decide_claim() gets called. The function itself cant fail from API issues cause it has no API calls.

5. Data to model: Decide_claim() doesnt use AI at all. The claim dict has employee_id, grade, vendor, expense_date, amount. The rules dict comes from CSV. Earlier_claims list has vendor and expense_date for duplicate checking. All this is synthetic data - no real employee info or receipts.

6. Data structures: Key structure is the duplicate check - I build a set of (vendor, date) tuples from earlier_claims using key() helper that normalizes vendor (strips spaces, lowercases). Then checking if current claim is duplicate is just one lookup "in seen" which is O(1) instead of looping through all earlier claims. Date comparison uses datetime.date objects with date.fromisoformat() not strings.

7. Cost and speed: Decide_claim() costs zero cause theres no AI call. Its just Python logic - set construction, date math with (today - expense_date).days, amount comparison. Super fast cause its all in-memory with synthetic data. The 3 checks always run and get returned in checks list even if decision is made early.

8. What I built: Commit 73f92f5 "Module 4: deciding a claim in code". I wrote decide_claim() with key() helper for vendor normalization, set construction for duplicates, three rule checks (FIN-001, FIN-003, FIN-008), and decision priority logic. Tests passed - pytest module 4 11/11, pytest all 43/43, ask.py with RC-14 approved AUTO-001, check.py 8/8. The checks list shows formatted strings like "₹1,200 against the grade 2 limit of ₹2,000". Guide-history/module-4/ has docs.

---

### Module 5: Signed Links and First Click Wins

1. Architecture: Module 5 adds manager approval through signed links. I built four functions in links.py - sign() makes HMAC-SHA256 signatures, make_token() builds tokens like "EXP-0035.approve.1795755245.signature", check_token() validates them, record_decision() updates database. Approvals.py orchestrates these (holds secret key, creates links, calls my functions).

2. Correctness: Check_token() validates everything - splits token into 4 parts, checks claim_id matches EXP-\d+, decision is approve or reject, expiry is 1-12 digits, signature is 64 hex chars. Then verifies signature with hmac.compare_digest() against expected signature. When I tested with approvals.py decide it printed "Decision recorded: approved" first time and "Decision already recorded" second time.

3. Guardrails: Two big guardrails - unforgeable links and first click wins. Sign() uses hmac.new(key, payload.encode("utf-8"), hashlib.sha256).hexdigest() which needs the secret key in data/approval.key, so nobody can forge links. Record_decision() does UPDATE with WHERE claim_id = ? AND status = 'manager_review' so only first click changes the row, second click gets rowcount 0 and returns False.

4. API failures: Module 5 has no API calls at all - its pure Python crypto and database. If secret key file is missing approvals.py would fail when loading it. If database connection fails record_decision() would raise sqlite3 error but thats handled by approvals.py which manages the transaction.

5. Data to model: No AI in Module 5 so nothing goes to model. The secret key in data/approval.key is 32 random bytes, never printed or logged. I checked with git grep for keys before committing and it found nothing. The token format is documented in links.py docstring but the signature cant be forged without the key.

6. Data structures: HMAC-SHA256 for unforgeable signatures - its like a hash but needs secret key so you cant fake it. Each signature is 64 lowercase hex characters. State machine for claim status - claims start as manager_review and can only transition to approved or rejected once. The WHERE clause with status check makes it atomic, no race condition if two clicks happen same time.

7. Cost and speed: Zero AI cost in Module 5. Check_token() runs in constant time cause hmac.compare_digest() doesnt short-circuit - it always compares all 64 characters even if first one is wrong, prevents timing attacks where attacker measures how long comparison takes. Record_decision() is one SQL UPDATE so its fast.

8. What I built: Commit 44e367d "Module 5: signed links and first click wins". I implemented sign() with HMAC, make_token() with f-string formatting, check_token() with regex validation and timing-safe comparison, record_decision() with guarded UPDATE. Tests passed - pytest module 5 9/9, pytest all 59/59, approvals.py list showed 2 waiting claims with links, decide recorded first click and rejected second, check.py 9/9. Kiro initially suggested now > expires_at but I changed it to now >= expires_at to match docstring "at or after" and test expectation. Guide-docs/ has all my Module 5 planning.
8. What I built: Commit 44e367d "Module 5: signed links and first click wins". I implemented sign() with HMAC, make_token() with f-string formatting, check_token() with regex validation and timing-safe comparison, record_decision() with guarded UPDATE. Tests passed - pytest module 5 9/9, pytest all 59/59, approvals.py list showed 2 waiting claims with links, decide recorded first click and rejected second, check.py 9/9. Kiro initially suggested now > expires_at but I changed it to now >= expires_at to match docstring "at or after" and test expectation. Guide-docs/ has all my Module 5 planning.
