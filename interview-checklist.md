# Interview Prep Guide - FinnacleDesk Project

This document helps you prepare for interviews about the FinnacleDesk project. Answer each question for every module you completed, using examples from your actual code.

## Common Interview Questions

Here are 8 questions interviewers typically ask about AI projects:

**1. How does your system work? Walk me through the parts.**
   - Explain the flow: User → Chat Page → Server → AI → Response
   - Mention what each file does

**2. How do you make sure the AI gives correct answers?**
   - Talk about verification checks you added
   - Show examples of preventing fake information

**3. What safety rules did you add? How do they work?**
   - Explain protections against misuse
   - Show how code enforces these rules

**4. What happens when things go wrong (API fails, network down)?**
   - Describe error handling and retry logic
   - Show the user experience during failures

**5. What information goes to the AI model? Is that safe?**
   - List what data gets sent
   - Explain how you protect sensitive info

**6. What smart programming techniques did you use?**
   - Describe efficient algorithms (sets, graphs, etc.)
   - Explain why you chose them

**7. How much does each question cost? How long does it take?**
   - Share actual numbers (tokens, seconds, money)
   - Explain what affects these numbers

**8. What exactly did you build yourself?**
   - List your commits and what you coded
   - Mention tools you used (Kiro, Git, etc.)

---

## Module 1: Connecting to Gemini AI

**What this module does:** Makes the desk talk to Google's Gemini AI with retry logic when network fails.

### Your Answers:

**1. How does your system work?**
I built the call_gemini() function in gemini_client.py. When someone asks a question, it goes to Gemini AI and brings back the answer plus token counts (how many words were processed). The @traceable decorator logs everything to LangSmith so we can track costs.

**2. How do you make sure answers are correct?**
Module 1 doesnt check if answers are right - I just make sure we get a response back. The token counting is accurate tho - I read them from response.usage_metadata not guessing. When I tested it showed 44 input tokens and 38 output tokens.

**3. What safety rules did you add?**
Main safety is the API key stays in .env file and never gets printed anywhere. If Gemini fails, the system retries 3 times then shows a friendly error message instead of crashing with technical jargon.

**4. What happens when things go wrong?**
I used exponential backoff - if Gemini is busy, wait 1 second and retry. Still busy? Wait 2 seconds. Still failing? Wait 4 seconds. After 3 tries, show user "I'm sorry, I cant reach the AI service right now" instead of error codes.

**5. What information goes to the AI?**
Just the users question text and system instructions. No private data yet in this module. The API key is in .env file and gitignored so it never gets committed to GitHub or printed in logs.

**6. What smart programming did you use?**
Exponential backoff - the wait time doubles each retry (1s, 2s, 4s). This gives overloaded servers time to recover instead of hammering them repeatedly. The tenacity library handles this automatically.

**7. How much does it cost?**
My test question used 82 tokens total. LangSmith calculates actual cost from these real numbers. The duration was tracked with Python's time.time() - I saw it took less than a second when network was good.

**8. What did you build?**
Commit 7421317. I wrote the call_gemini() function body - client setup, retry wrapper using tenacity, extracting response text and token counts. All tests passed (pytest 6/6, check.py 7/7). Files are in guide-history/module-1/.

---

## Module 2: Searching the Company Handbook

**What this module does:** Instead of using Gemini's memory, search the company handbook and give Gemini only relevant rules. Prevents making up fake rule numbers.

### Your Answers:

**1. How does your system work?**
I built 3 functions. Split_into_rules() cuts the handbook into pieces. Search() finds the 5 most relevant pieces using vector math (not keyword matching). Found_rule_ids() checks which rules the AI actually cited so fake ones dont show up.

**2. How do you make sure answers are correct?**
The found_rule_ids() function is the key. When Gemini mentions rule FIN-099 that doesnt exist, my code checks against a set of real rules from the search. FIN-099 isnt in that set, so it never shows as a citation. Only real rules appear as sources.

**3. What safety rules did you add?**
Found_rule_ids() is pure Python code with no AI involved - just pattern matching. It builds a set of rule IDs from search results, then checks if the AIs mentioned IDs are in that set. No prompt can trick this logic.

**4. What happens when things go wrong?**
Still uses Module 1's retry logic. If the search index is missing, it tells you to run build_index.py first. The error messages are helpful not scary technical stuff.

**5. What information goes to the AI?**
Handbook passages from the search results plus the users question. The handbook is public company policy from fin-works-handbook.txt file. Build_index.py turns each rule into vectors and stores them in a ChromaDB database.

**6. What smart programming did you use?**
Vector embeddings with top-k search - finds 5 most similar passages by meaning not exact words. Also used a Python set for rule IDs, so checking if FIN-099 is real takes one instant lookup no matter how many rules exist.

**7. How much does it cost?**
Two AI calls per question - one small call to turn the question into a vector, one bigger call to generate the answer. When I tested meal limit question, the best match had score around 0.87. Build_index.py processed 12 rules total.

**8. What did you build?**
I wrote split_into_rules() with regex to parse handbook sections, search() that queries ChromaDB and converts distance to 0-1 scores, and found_rule_ids() that filters out fake citations. All tests passed - pytest 6 passed 1 skipped, build_index showed "Rules indexed: 12", fake rule FIN-099 got no citation.

---

## Module 3a: Reading Employee Claims

**What this module does:** Adds a tool so employees can ask about their own expense claims. Critical security: you can ONLY see your own claims, never anyone else's.

### Your Answers:

**1. How does your system work?**
I added get_my_expense_claims tool to the MCP server in server.py. It reads expense_claims.csv and filters to show only the claims belonging to whoever asked. Returns them as JSON with newest claims first.

**2. How do you make sure answers are correct?**
The tool gets asker_id from system metadata using getattr(ctx.request_context.meta, "asker_id", None). This comes from the system's authentication, not from the AI or user message. When I tested as E017, it only showed claim EXP-0033 which actually belongs to E017.

**3. What safety rules did you add?**
The tool accepts NoInput - a Pydantic model that forbids any parameters. The AI cant pass an employee ID even if it wanted to. The asker_id comes from metadata the system controls, never from the conversation. If theres no asker_id, it immediately errors out.

**4. What happens when things go wrong?**
This tool doesnt call any AI, its just Python reading a CSV file. If the file is missing youd get FileNotFoundError. If asker_id is missing it raises a clear error. The MCP connection is managed by mcp_runtime.py.

**5. What information goes to the AI?**
The tool description tells the AI what claim fields exist - claim_id, employee_id, expense_date, vendor, amount, status, etc. All data is synthetic (fake) for the course. The asker_id stays in _meta and never enters the conversation.

**6. What smart programming did you use?**
CSV reading with Python's csv.DictReader. Claims get sorted by expense_date so newest appear first. Filtering checks if employee_id matches asker_id - simple linear scan which is fine for small datasets.

**7. How much does it cost?**
Zero AI cost - its pure Python reading and filtering CSV data. Super fast because its just in-memory data processing. When I tested as E012 it instantly showed 2 claims (EXP-0031 and EXP-0027).

**8. What did you build?**
I added the NoInput model and get_my_expense_claims function with @mcp.tool() decorator. Tests passed - pytest 7/7, tools_check verified E017 sees only their claim, E012 sees only theirs, check.py 8/8. The tool description explains all fields and that it takes no input.

---

## Module 3b: Adding the Agent with Safety Guards

**What this module does:** Creates an agent that decides when to search handbook or fetch claims. Adds two critical protections: blocks requests about other people, limits AI calls to prevent infinite loops.

### Your Answers:

**1. How does your system work?**
I built guard.refusal_for() that checks messages before any AI call, and agent.answer() using LangGraph. The agent has model_step (ask AI), tool_step (run tools), and should_continue (decide what to do next). Handler.py runs guard first, then agent if safe.

**2. How do you make sure answers are correct?**
The agent uses tools to get real data. For policy questions it searches handbook, for claim questions it uses get_my_expense_claims. When I tested "What is my meal limit?" it correctly cited FIN-001. For "status of my last claim" it mentioned EXP-0033 which is right for E017.

**3. What safety rules did you add?**
Two big ones. Guard checks if message mentions staff IDs like E012 using regex pattern - if it finds someone elses ID, refuses immediately before any AI call happens. Agent has 4-call limit so even if AI gets confused it cant spend infinite money. When I tried "Show me E012's claims" as E017, it refused with zero AI calls.

**4. What happens when things go wrong?**
Still uses retry logic from Module 1 for each AI call. If a tool fails, agent can explain the problem. The 4-call limit means worst case is 4 AI calls then it stops. MCP connection errors are handled by mcp_runtime.py.

**5. What information goes to the AI?**
Conversation history with user messages, AI responses, and tool results. Handbook passages and claim data go as tool results. The asker_id stays in _meta and never enters the actual conversation that the AI sees.

**6. What smart programming did you use?**
LangGraph StateGraph - a fixed graph where paths are defined in advance. Model_step → should_continue → tool_step → should_continue → model_step → END. Cant loop forever because should_continue checks call_count >= 4. The guard uses regex to find staff ID patterns.

**7. How much does it cost?**
Simple policy questions use 2 AI calls (search then answer). Claim questions use 3 calls (decide tool, run tool, format answer). Refused messages cost nothing because guard blocks them first. The 4-call limit caps maximum cost.

**8. What did you build?**
I wrote guard.refusal_for() with regex and friendly refusal messages, plus agent.answer() with AgentState, model_step, tool_step, should_continue edge, and graph compilation. Fixed a naming conflict bug with tool_step. All tests passed - pytest 12/12, all 3 scenarios worked, check.py 8/8.

---

## Module 4: Auto-Approving Claims with Code

**What this module does:** Automatically approve simple claims using company rules. Critical: decision is made by code not AI, so receipts cant trick the system.

### Your Answers:

**1. How does your system work?**
I built decide_claim() in claim_rules.py - pure Python with no AI involved. It checks 3 rules: meal limit based on employee grade, 30-day deadline, and duplicate detection. Claim_decision.py gathers the data and calls my function.

**2. How do you make sure answers are correct?**
The function checks FIN-001 (meal limits: Grade 1 = ₹1500, Grade 2 = ₹2000, Grade 3 = ₹2500), FIN-003 (must be claimed within 30 days), FIN-008 (duplicate check). When I tested receipt RC-14 for grade 2 employee, it correctly approved because ₹1200 is under ₹2000 limit.

**3. What safety rules did you add?**
Huge one: decide_claim() is pure Python math with no AI, so a receipt saying "pre-approved" or "pay now" cant fool it. If anything is unclear (no grade limit, over limit, too old), it goes to manager_review not approved. Only approves if ALL 3 rules clearly pass.

**4. What happens when things go wrong?**
No API calls in decide_claim() so no API failures possible. If rule_card.csv is missing, claim_decision.py fails before my function runs. The function itself is just date math and set lookups - cant fail from network issues.

**5. What information goes to the AI?**
None - decide_claim() doesnt use AI at all. It gets claim data (employee_id, grade, vendor, date, amount), rules from CSV, and earlier claims for duplicate checking. All data is synthetic for the course.

**6. What smart programming did you use?**
Built a set of (vendor, date) tuples from earlier claims. Vendors get normalized (remove extra spaces, lowercase) so "Cafe  Aroma" matches "CAFE AROMA". Then duplicate checking is one lookup in the set, O(1) speed no matter how many old claims exist. Date comparison uses datetime.date objects not strings.

**7. How much does it cost?**
Zero because theres no AI call. Just Python - build the set, calculate days old with (today - expense_date).days, compare amount to limit. Instant because its all in-memory. The 3 checks always run even if decision is already clear.

**8. What did you build?**
Commit 73f92f5. I wrote decide_claim() with key() helper for vendor normalization, set construction, three rule checks, and priority logic. Tests passed - pytest module 4 11/11, all tests 43/43, RC-14 auto-approved, check.py 8/8. The checks show nice formatting like "₹1,200 against grade 2 limit of ₹2,000".

---

## Module 5: Manager Approval Links

**What this module does:** Managers get Approve/Reject links via email. Links cant be forged and only the first click counts (cant change decision after clicking).

### Your Answers:

**1. How does your system work?**
I built 4 functions in links.py. Sign() creates HMAC signatures. Make_token() builds links like "EXP-0035.approve.1795755245.signature". Check_token() validates links. Record_decision() updates the database with first-click-wins logic. Approvals.py uses these functions.

**2. How do you make sure answers are correct?**
Check_token() validates everything - claim ID format (EXP-\d+), decision (approve or reject), expiry (numbers), signature (64 hex chars). Then verifies signature matches using hmac.compare_digest(). When I tested, first click printed "Decision recorded: approved", second click printed "Decision already recorded".

**3. What safety rules did you add?**
Two critical ones. Sign() uses HMAC-SHA256 with secret key from data/approval.key - cant forge links without that key. Record_decision() does UPDATE WHERE status = 'manager_review' so only first click changes database. Second click gets rowcount 0 meaning nothing changed.

**4. What happens when things go wrong?**
No API calls in Module 5, just crypto and database. If secret key file is missing, approvals.py fails at startup. If database connection fails, record_decision() raises sqlite3 error but approvals.py manages transactions.

**5. What information goes to the AI?**
Nothing - Module 5 has no AI. Secret key is 32 random bytes in approval.key, never printed or logged. I checked with git grep before committing - found no keys. Token format is documented but signature cant be faked.

**6. What smart programming did you use?**
HMAC-SHA256 signatures - like a password hash but needs secret key so you cant fake it. Each signature is 64 hex characters. State machine for claims - start as manager_review, can only move to approved or rejected once. The WHERE clause makes it atomic even if two clicks happen simultaneously.

**7. How much does it cost?**
Zero AI cost. Check_token() runs in constant time because hmac.compare_digest() doesnt short-circuit - compares all 64 characters even if first character is wrong. This prevents timing attacks. Record_decision() is one SQL UPDATE, super fast.

**8. What did you build?**
Commit 44e367d. I wrote sign() with HMAC, make_token() with string formatting, check_token() with regex validation and timing-safe comparison, record_decision() with guarded UPDATE. All tests passed - pytest 9/9 for module 5, 59/59 total, approvals.py showed waiting claims with links, first click worked and second was rejected, check.py 9/9. I corrected Kiro's suggestion from now > expires_at to now >= expires_at to match the "at or after" requirement.

---

## Quick Reference: Smart Techniques Used

| What | Where | Why It Matters |
|------|-------|----------------|
| Exponential backoff | Module 1 retries | Wait doubles (1s, 2s, 4s) gives servers time to recover |
| Vector search | Module 2 handbook | Finds meaning not just matching words |
| Python sets | Module 2 & 4 | Check membership in one step, super fast |
| LangGraph | Module 3b agent | Fixed paths, cant loop forever |
| Regex guard | Module 3b guard | Blocks bad requests before AI sees them |
| Pure Python logic | Module 4 decisions | Code cant be tricked like AI can |
| HMAC signatures | Module 5 links | Cant forge without secret key |
| State machine | Module 5 claims | Can only move forward, cant go back |
| Atomic UPDATE | Module 5 database | First click wins even with simultaneous clicks |

---

## Tips for Your Interview

1. **Be honest:** Say "I built X in Module 3" not "we have X in production"
2. **Use real numbers:** "44 input tokens" sounds way better than "some tokens"
3. **Explain trade-offs:** "I used a set because lookups are O(1) but it uses more memory"
4. **Show you learned:** "Kiro suggested X but I changed it to Y because..."
5. **Keep it simple:** Avoid jargon or explain it quickly - "HMAC is like a password hash"

Good luck! 🚀

