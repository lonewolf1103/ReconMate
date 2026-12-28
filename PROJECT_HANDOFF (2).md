# ReconMate — Project handoff

## Evidence and scope
This handoff is based on the conversation and project summary, not a fresh repository inspection. Code snippets and user test reports are distinguished from unverified assumptions. No secrets are included. Verify the current checkout before modifying code.

## 1. Project overview
ReconMate is a full-stack financial reconciliation portfolio application. It ingests invoice and payment CSVs, reconciles them deterministically, stores session results, and presents dashboards and historical results. A local AI assistant explains reconciliation data and retrieves written company policies. Intended users are people reviewing invoice/payment discrepancies; specific production users and deployment requirements are not established.

## 2. Technology stack
- Backend: Python, FastAPI, Pydantic, Pandas, RapidFuzz, SQLite, pytest.
- AI: LangChain tools, ChatOllama with `llama3.1:8b` at temperature 0; Ollama local runtime. Policy retrieval uses `search_policies`; ChromaDB is mentioned in prior context but verify its integration.
- Frontend: React 19, Vite 8, JavaScript, Tailwind CSS v4, Axios, React Router DOM, Lucide React, Recharts.
- Windows development; Git/GitHub. Repo: https://github.com/lonewolf1103/ReconMate.git (main); local root `D:\Coding Playground\Full Stack Projects\Recon Mate`.

## 3. Architecture
CSV uploads -> Python reconciliation engine -> SQLite session/results -> FastAPI -> React dashboard and session details. AI path: POST /ask -> Ollama availability check -> ask_agent(question) -> LLM and tools -> JSON response. Tools retrieve latest session data or policy excerpts; transaction IDs may be automatically inspected and facts injected before the LLM call. The agent has a bounded tool loop and a fabrication guard. No established conversational history or historical-session selection for the AI.

## 4. Project structure (known paths, not exhaustive)
- `Backend/app/main.py`: FastAPI routes and request model.
- `Backend/app/reconciliation.py`: deterministic engine.
- `Backend/app/database.py`: SQLite persistence and queries; DB path is `Backend/reconmate.db`.
- Agent/tool/policy modules exist; exact paths need verification.
- `Frontend/src/App.jsx`: routing.
- `Frontend/src/Services/api.js`: Axios instance, base URL `http://127.0.0.1:8000`.
- `Frontend/src/pages/Assistant.jsx`: placeholder.
- `Frontend/src/pages/SessionDetails.jsx`: historical session detail view.
- `Frontend/src/.../RecentActivity.jsx`: activity list; verify directory.
- `Frontend/src/index.css`, `main.jsx`: global styling and entry point.

## 5. Implementation status
Reported completed and tested: reconciliation engine, API-backed dashboard summary/chart, recent activity and historical session details. User tested sessions 1 and 2 and invalid URL; reported success and commit/push. Historical details commit: `feat: add historical session details page`; activity commit: `feat: connect recent activity to session history API`.
Backend AI agent and six tools are implemented in shared snippets; actual runtime behavior and tests need verification. Assistant frontend is not implemented beyond placeholder. Session-aware AI is proposed, not implemented. Upload, invoices and payments pages/routes exist in context; completeness not established. MVP scope previously excludes LangGraph, Docker, auth and OCR.

## 6. Architecture decisions
- Deterministic reconciliation, not LLM-generated financial calculations; LLM explains tool-provided facts. System prompt requires tool facts, no guessing or calculation, and policy answers only from retrieved excerpts.
- SQLite sessions preserve historical results; session detail queries explicitly filter by session ID.
- Local Ollama/Llama 3.1 8B and bounded tool calls; `looks_fabricated` blocks suspicious answers. Why this particular model and rejected alternatives are not recorded.
- Latest-session-only AI tools currently use `get_latest_session_id()`; historical AI context is an identified gap, not a completed decision. Optional session_id through request/agent/tools was suggested, not finalized.
- Midnight Glass UI: navy #071426, sidebar #0B1B32, blue #3B82F6, translucent cards and ambient gradient. Removed opaque layout background to expose gradient.
- No other rejected alternatives or detailed decision rationales recovered; verify with user rather than inventing them.

## 7. Database and API
SQLite `sessions(id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT NOT NULL)`; `invoice_results` and `payment_results` created dynamically using pandas `to_sql`, with `session_id`. Exact SQL types, constraints and full schemas require inspection. Invoice fields used in UI: invoice_id, customer_name, amount, paid, difference, status. Payment fields: payment_id, customer_name, amount, payment_date, linked_invoice, needs_review, is_duplicate. Relationship: results belong to sessions; payment may link to an invoice.

Known routes: GET `/health`, POST `/upload/invoices`, POST `/upload/payments`, POST `/reconcile`, GET `/summary`, GET `/invoices/unmatched`, POST `/ask`, GET `/results`, GET `/sessions`. Inspect code for upload formats, other parameters and response schemas.
- `/results?session_id=2`: defaults to latest if omitted, 404 for missing/invalid session; returns session_id, summary, invoices, payments. `/sessions` returns session_id, created_at, invoice_count, payment_count, matched_count (payment count includes duplicates).
- `/summary` example: `{"session_id":2,"summary":{"MATCHED":6,"MISMATCH":1,"PARTIAL":1,"UNPAID":1}}`.
- `/ask` request: `{"question":"..."}`; Pydantic min_length=1, max_length=500. If Ollama unavailable: HTTP 503, detail `The AI model is not available. Start Ollama and try again`. Otherwise returns answer, tools_used, sources; blocked=true when fabrication guard blocks. Tool entries have tool and args; automatic ID inspections also have automatic=true. Sources are unique policy source filenames; system prompt says not to include filenames in answer. Step limit returns an explanatory answer.

## 8. Current development state
We are preparing AI assistant frontend integration, but paused to inspect backend session semantics. Last shared code was the full `ask_agent(question)` implementation, previously shared again rather than confirming all call sites. It creates ChatOllama, calls `facts_for_ids(question)`, injects verified facts, invokes tools via `TOOLS_BY_NAME`, accumulates policy sources and tool calls, and returns a guarded answer or step-limit message. `MAX_STEPS`, `facts_for_ids` and `looks_fabricated` definitions have not been inspected in this exchange. `/ask` calls `ask_agent(request.question)` only. Do not assume it can answer historical session questions.

## 9. Bugs and issues
- Historical-session AI mismatch: all five data tools independently select the latest session, while historical details can show another session. Policy search is session-independent. Verify `facts_for_ids` too before changing scope.
- No other confirmed unresolved bugs. Earlier Vite config failure and layout background issue were discussed; current status of the former is not independently verified. Session detail invalid URL was tested by user.

## 10. Pending tasks (priority order)
1. Verify actual code and call sites for `ask_agent`, `facts_for_ids`, tools and database functions; establish session behavior end-to-end.
2. Decide with user whether to keep AI latest-only with explicit UI labeling or implement session-aware requests; do not silently change behavior. If implementing, design validation and ensure automatic facts and all data tools use the same selected session, including concurrency safety; test latest, historical, invalid and absent sessions.
3. Build Assistant.jsx incrementally: input, submit to /ask, loading/error state, answer and sources display; clarify session scope and test Ollama unavailable. Design chat history semantics before claiming multi-turn support.
4. Verify remaining pages, tests and MVP scope against code; exact roadmap beyond this is not established.

## 11. Important context
Engine `reconciliation.py`: TOLERANCE=1, MISMATCH_LIMIT=0.10, NAME_THRESHOLD=85. Functions include add_paid_column, flag_duplicates, get_status, add_status_column, clean_name, link_payments, reconcile. Reconcile returns result and flagged payments; duplicate payments excluded from paid totals. Sample session has 9 invoices and 9 payments, 6 matched, 1 mismatch, 1 partial, 1 unpaid; PAY-5008 duplicate, PAY-5009 needs review. Session 1 and 2 sample data identical, so use distinct data to test session isolation.

Six tools: get_reconciliation_summary, get_unmatched_invoices_tool, find_duplicate_payments, inspect_transaction(transaction_id), get_outstanding_amounts, search_reconciliation_rules(query). First five use latest session, return NO_RUN if none; inspect normalizes ID and returns error if not found. Policy search returns up to three excerpts with source and text, or empty excerpts and note. Prompt restricts answers to reconciliation counts, problem invoices, duplicates, individual transactions, outstanding/overpaid amounts and written policies; refuses unrelated questions with fixed text. Rupees only, no invented policy or numbers.

## 12. Development instructions
Mentor, don't take over: give one small step at a time, explain why, let the user write code, review and test before proceeding. Do not provide full implementations unless explicitly requested. Correct mistakes directly. User often replies 'done'; request relevant evidence before advancing. After each completed and tested component or feature, remind them to commit and push to GitHub. Use a friendly, concise tone. DSA-specific mentoring rules apply to DSA, not automatically to this full-stack task.

## Verification gaps
Inspect repository tree and current git status/commit; exact agent/tool/policy module paths, dependency versions, schemas, upload contracts, test coverage, policy indexing and retrieval setup, agent call sites, facts_for_ids session selection, and whether any chat history is persisted. No repository or uploaded files were independently inspected for this handoff. Do not infer that proposed work is already implemented.

## EXACT NEXT ACTION
Ask the user to use VS Code global search for `ask_agent(` and report all occurrences (definition and callers). The user just pasted the function body, not the search results. Then inspect `facts_for_ids` and its session selection before proposing a session-aware design. Keep code unchanged until the scope is agreed.
