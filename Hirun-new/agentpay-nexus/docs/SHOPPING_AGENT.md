# Shopping Agent (Jayalath): how the agent understands and refines requests

This changes **only the Shopping Agent**. The Merchant's catalogue search (`search_catalogue`), carts and checkouts are used through their existing interfaces, unchanged. The Wallet, Bank and Audit are untouched, apart from the agent writing its own audit events.

## 0. Where the code is
All Shopping Agent backend code is in its own module, `backend/app/shopping_agent/`:

| File | What it holds |
|---|---|
| `service.py` | The **`ShoppingAgent` class** from the UML class diagram: `interpret_intent`, `search_products` (ranking), `start_session`, `refine`, `list_sessions`, `progress`, `prepare_mandate_contents`, `request_review`, `submit_checkout_mandate`. It raises `AgentError` for refusals (404, 409, 422). |
| `router.py` | The `/api/shopping/...` endpoints (FastAPI `APIRouter`). Thin: each one calls a `ShoppingAgent` method. |
| `intent.py` | Rule-based reading of requests and follow-ups, and offer ranking |
| `llm_intent.py` | Optional AI reading with Claude |
| `progress.py` | The timeline (`add_progress`, the bank's payment steps, trace lookup) |
| `stream.py` | Live progress over Server-Sent Events |
| `ports.py` | `Collaborators`: what the agent needs from the Merchant (`search_catalogue`, `product_view`, `verify_checkout_mandate`), the Wallet (`mandate_view`) and Audit (`audit`). This is the UML `<<interface>> MerchantCatalogue`. |

**How it connects:**
- `app/main.py` keeps the other four components. At the end it connects the agent to their functions (`connect(Collaborators(...))`) and adds its endpoints (`app.include_router(...)`).
- The agent never imports the other components' code, so it could later run as a separate service by connecting HTTP clients instead.
- Small shared helpers (`uid`, `money`, `iso`…) are in `app/common.py`.

## 1. Understanding the request (`backend/app/shopping_agent/intent.py`)
| The shopper writes | The agent understands |
|---|---|
| "wireless noise-cancelling headphones under $150" | words *wireless, noise, cancelling, headphones*; at most **$150** |
| "headphones above $100" / "headphones 120 dollars" | at least $100 / at most $120 |
| "cheapest headphones" / "premium headphones" | cheapest first / most expensive first |
| "2 headphones", "two pairs of headphones" | **quantity 2**: the total (2 × price) must fit the budget |
| "earphones" | also searches *headphone, earbud, headset* (synonyms); plurals match the singular |
| "earphones for my mum" | filler words ("for my mum") are ignored |
| "please find the best one" | no product words, so the agent asks the shopper to describe the product (unchanged) |

- **Price limit:** the lower of the limit in the request and the budget box.
- **Searching:** the agent sends the words and their synonyms to the Merchant's search, then ranks the offers itself.
- **Ranking:**
  - an offer must match **most** of the request's words, so a keyboard that is only "wireless" isn't shown for "wireless noise-cancelling headphones";
  - in-stock offers come first;
  - then more matched words, or the requested price order.

## 2. Follow-up messages (`POST /api/shopping/sessions/{id}/refine`)
After the agent shows offers, the shopper can refine **the same search**:

| Follow-up | Effect |
|---|---|
| "cheaper" | only offers cheaper than the first one, cheapest first |
| "show another one" | skip the first offer |
| "only Sony", "with noise cancelling" | every offer must mention these words |
| "under $100", "above $50" | new price limit |
| "make it 2" | quantity 2 |
| "any price" | remove the extra limits (the budget still applies) |
| "something more expensive" | most expensive first |

- **A new request instead:** a message that names new products, such as "keyboard under $100", is **not** a refinement. The API answers `{"refined": false}` and the screen starts a new search.
- **New budget:** changing the budget box also starts a new search.
- **Audit:** each follow-up is stored as a request record (`ShoppingRequest`), shown as a "Search refined" step in Activity, and audited as `shopping.request.refined`.
- **After checkout:** once the checkout has been created, refining returns 409 ("start a new request").

## 3. Helpful "no results" replies
- **Something matches but costs too much:** "Nothing fits. The closest match is JBL Tune 770NC at $99.00 ($198.00 for 2)." The reply has a **"Search again with a $198 budget"** button.
- **The merchant doesn't sell it** ("garden hose"): the agent says so and suggests products it does sell, as buttons.

## 4. Screens
- **Assistant:**
  - an "I understood: …" line;
  - follow-up chips (Cheaper, Show another one, Only *brand*, Any price);
  - "Lowest price" / "Premium pick" labels;
  - quantity in the checkout summary (price × qty, total), and the cart is created with that quantity.
- **Activity:** "Price limit" and "Order & quantity" tiles, plus "Search refined" steps in the timeline.

## 5. UML
`docs/uml/01_Jayalath_Shopping_Agent.drawio`:
- **Class page:**
  - `Constraints` is now implemented (as `Intent` in the code), with its fields and `refine()`;
  - `ShoppingAgent` gains `refine()` and `rankOffers()`;
  - the MVP note is updated.
- **ER page:** matches the tables.
  - REQUEST_RECORD is `shopping_requests` (one row per request and follow-up), and PROGRESS_UPDATE is `session_progress`.
  - INTENT_CONSTRAINT is shown as **embedded JSON** (`constraints_json` in the session and in each request), not its own table, so the link is 1 to 1.
  - USER, CHECKOUT and PAYMENT_TRANSACTION are marked as owned by other components.
  - No entity is "[proposed]" any more.
- **Activity page:**
  - after the results, the shopper decides **"Refine the results?"**:
    - **[follow-up]:** the agent refines the constraints (cheaper, another, only X, price, quantity), records the request and audits it, then the **Merchant search runs again**;
    - **[new products named]:** back to "Submit request";
    - **[choose an offer]:** checkout as before;
  - the interpret, rank and no-match steps are renamed to match the code;
  - the MVP note is updated.

Live progress streaming is implemented (`ProgressStream (SSE)` on the Class page; "stream progress live (SSE)" on the Activity, sequence and use-case pages). AI request reading is implemented as an optional adapter (`provider: rules | anthropic` on the Class page; "Claude when enabled, else rules" on the Activity page).

## 5b. Live progress (Server-Sent Events)
`GET /api/shopping/sessions/{id}/events` keeps a connection open and **pushes each step as it happens**. The Activity page no longer asks the server every 3 seconds.

| Event | When | Data |
|---|---|---|
| `progress` (with an `id`: 1, 2, 3…) | every new step: catalogue searched, search refined, cart, checkout, Wallet handoff, approval, Merchant check, **payment approved or declined**, order completed | the step, message, trace ID and time |
| `status` | the session status changes | the status and the number of steps so far |
| `end` | the purchase is completed; the stream closes | the final status |
| `timeout` | nothing finished within `?timeout=` seconds (default 300, maximum 900) | the current status |

- **Reconnecting:** the browser reconnects by itself after 3 seconds and sends the last `id` it received (`Last-Event-ID`). The server then sends **only the steps it missed**.
- **Idle connections:** a keep-alive comment every 15 seconds stops proxies from closing a quiet stream.
- **Fallback:** if streaming fails 3 times (for example a proxy that doesn't allow streaming), the page switches to refreshing every 3 seconds.
- **On screen:** a badge shows the state: **Live**, **Reconnecting…**, **Refreshing every 3 s** or **Finished**.
- **How it's built:** the server checks the database every 0.5 seconds for new steps. That's simple and works with SQLite and PostgreSQL, with no message broker. The other components only write progress rows as before; they don't change.
- **Measured locally:** a step appeared in the browser about 140 ms after the action.

**Payment steps (FR-03):** the timeline (`/progress` and the stream) also shows the Mock Bank's decision on the session's checkouts, read-only from the Bank's records:
- "Payment approved by the bank";
- "Payment declined by the bank": for example *"Mock Bank declined the payment of 99.00 USD: insufficient funds"*, shown in red.

The Bank's code is unchanged. Evidence that fails the Bank's checks is rejected before any payment is recorded; the Wallet shows that rejection.

## 5c. AI request reading (optional, Claude)
`backend/app/shopping_agent/llm_intent.py` lets **Claude** read the request instead of the rules. It returns the **same fields**: product words, price limits, order and quantity. The rest of the agent (search, ranking, follow-ups, suggestions) doesn't change.

| | |
|---|---|
| **Off by default** | It turns on only with `AGENT_LLM=anthropic` **and** an Anthropic API key (`ANTHROPIC_API_KEY`). Without them the rules are used, as before. |
| **Model** | `claude-opus-5-5` by default (change it with `AGENT_LLM_MODEL`), at **low effort**, because reading one sentence is a short task. |
| **Always valid JSON** | Structured outputs: Claude must answer in a fixed JSON shape (a Pydantic model), so there's no text parsing. |
| **Checked before use** | Words are cleaned (lower case, filler and number-only words removed, at most 8). Prices must be positive. An impossible range keeps only the maximum. Quantity is clamped to 1–10. |
| **Safe fallback** | The rules are used if anything goes wrong: no key, a 10 s timeout, a rate limit, an API error, Claude declining, an invalid answer, or no product words. The reason is saved (`interpreter_note`) and shown on screen. |
| **Refusals** | The request asks the API to retry on a fallback model if Claude declines (server-side `fallbacks`); if that also declines, the rules are used. |
| **What the AI can do** | Only read text. It can't search, buy, approve or pay. The shopper's text is treated as data, and the system prompt tells Claude to ignore instructions inside it. |
| **On screen** | "Read by AI" next to "I understood", or "Rules · *reason*" when the AI was on but not used. Activity shows "Read by AI (Claude)" or "Read by rules". |

**Example:** "something wireless to listen to music, cheap please, max 130". The rules only see *wireless, listen, music*. Claude understands *wireless headphones*, at most $130, cheapest first.

**Turning it on:**
- **Choreo:** in the API's config form, set `AGENT_LLM` = `anthropic` and add the `ANTHROPIC_API_KEY` secret.
- **Docker Compose:** put `AGENT_LLM=anthropic` and `ANTHROPIC_API_KEY=...` in `.env`.
- **Locally:** export the same two variables before starting the API.

**Cost and privacy:**
- Each **new** search makes one call to Claude; follow-ups use the rules. At low effort that's a small request, but it **costs money per search**.
- The shopper's request text is **sent to Anthropic**. Mention both in the viva.
- The demo works fully with the AI off.

## 6. Tests
- **Backend:** 3 new tests in `backend/tests/test_flow.py`:
  - request reading: price words, sort, quantity, synonyms;
  - suggestions;
  - follow-ups: cheaper, any price, only, quantity, new-request detection, audit, 409 after checkout.
- **Frontend:** `src/Assistant.test.tsx`: a follow-up goes to `/refine`; a new request starts a new session and shows the suggestions.
- **Streaming:**
  - backend: every step arrives in order with ids, the stream ends on completion, a reconnect resumes, and an open session times out;
  - frontend (`src/ProgressStream.test.tsx`): steps arrive live, `end` closes the stream, and three failures switch to refreshing.
- **AI reading:**
  - backend:
    - off by default, so the rules are used;
    - when on, Claude's answer drives the search, and the request sends the right model, effort, schema and fallbacks;
    - an API error, timeout, refusal, invalid JSON or an answer with no product words falls back to the rules, with the reason saved;
    - odd values are cleaned up;
  - frontend: the "Read by AI" badge.

## 7. Requirements status (proposal Appendix B/C)
| Requirement | Shopping Agent status |
|---|---|
| **FR-02** Conversational request capture | ✅ The original request and the understood constraints are stored for each session, and each follow-up is stored too |
| **FR-03** Streaming of request, checkout and payment progress | ✅ Live Server-Sent Events, including the bank's payment decision. The chat reply itself arrives in one piece, not word by word |
| **FR-14** Audit events | ✅ Request captured, unclear request, progress, refinement, mandate content, CheckoutMandate result |
| **FR-16** Failure-safe rejection | ✅ For the agent's part: unknown ids → 404; wrong state, tampered Checkout JWT or rejected CheckoutMandate → 409 (and audited). ⚠️ Session ownership checks wait for real login (FR-01) |
| **NFR-02** Deterministic controls | ✅ The AI only reads the request; prices, stock, signatures and payments are decided by code |
| **NFR-09** Tests and coverage (≥ 75%) | ✅ **95.1%** statement coverage of the Shopping Agent code. Run `python -m coverage run --branch -m pytest -q`, then `python scripts/coverage_shopping_agent.py` |
| **NFR-12** Privacy | ✅ Mock data only; the API key is a secret; no secrets in logs. The shopper's text goes to Anthropic only when AI reading is on |
| **NFR-13** Observability | ✅ A trace ID on every session, progress and audit event |
| **NFR-04** Performance (25 users, 2 s) | ✅ **PASS**: 100% of 6,564 requests within 2 s; p95 426 ms; 0 errors, with 25 users each keeping a live stream open. See `docs/LOAD_TEST.md`. Measured locally, not yet on Choreo |
| **NFR-08** Accessibility | ✅ **PASS**: 0 axe-core violations (WCAG 2.x A/AA) across 8 screen states in both themes; a keyboard-only purchase works with visible focus; contrast, headings, landmarks, focus ring, skip link and live chat region all fixed. See `docs/ACCESSIBILITY.md`. No screen-reader user test yet |

Coverage on 2026-11-29, measured over the whole `app/shopping_agent/` module: **95.9%**. `service.py`, `router.py` and `progress.py` are at 100%, `stream.py` 91.1%, `intent.py` 94.5% and `llm_intent.py` 90.5%. The lines not covered are some defensive fallbacks, the stream's 15-second keep-alive, and the "session deleted while streaming" path.

## Limits (for the viva)
- **Streaming:** each open stream holds one server worker thread and checks the database every 0.5 s. That's fine for a demo. A production system would use a message broker or database notifications. Behind Choreo's gateway, streaming may be buffered; the page then falls back to refreshing every 3 s.
- The rules are deterministic, so unusual wording may not be understood. The optional AI reading helps, but only when it's turned on.
- **AI reading:**
  - adds about 1–5 s to a new search;
  - has not been tested against the live API here. The tests use a mock of the Anthropic API that checks the exact request (model, effort, JSON schema, fallbacks) and every fallback path. Try one real search with a key before the viva.
- With the current 3 demo products, many searches find nothing. The rules don't depend on the catalogue size and get more useful when the Merchant catalogue grows.
