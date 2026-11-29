# Load test (NFR-04)

**Requirement (proposal, Appendix C):** with 25 concurrent demo users, at least 95% of non-LLM API requests should finish within 2 seconds in the test environment.

**Result on 2026-11-29: PASS.** **100%** of 6,564 requests finished within 2 s. The slowest 5% took more than **426 ms**, and the slowest request of all took 963 ms. There were **0 errors**.

## How it was tested
**The script:** `backend/scripts/load_test.py`. It uses only `httpx`, which is already a dependency.

**25 simulated shoppers ran at the same time for 60 seconds.** Each one repeated:
1. A search (`POST /shopping/sessions`), with a mix of 8 requests such as "cheapest headphones" and "2 headphones".
2. A "cheaper" follow-up (`/refine`).
3. The timeline (`/progress`) and the past-requests list (`GET /shopping/sessions`).
4. Every third round, a **full purchase**: cart → checkout → mandate content → Wallet approval → Merchant check of the CheckoutMandate → Wallet payment (Mock Bank) → timeline.

**At the same time, every shopper kept the live Activity stream open** (`/events`) on its latest session, like a user with the Activity page open.

**The setup:**

| | |
|---|---|
| API | One `uvicorn` process, started the same way as the Dockerfile; AI request reading off |
| Database | PostgreSQL 16 (local) |
| Machine | 4 CPUs, 15 GB RAM: a cloud development container, **not Choreo** |
| Demo data | Stock and the account balance and limits were raised before the test, so purchases weren't stopped by "out of stock" or "insufficient funds" |

**To repeat it:**
1. Start the API with AI reading off.
2. Optionally raise the stock and balances in the database.
3. From `backend/`, run `python scripts/load_test.py --base http://localhost:8000/api --users 25 --seconds 60`.

The script prints a table per endpoint and PASS or FAIL. Its exit code is 1 on FAIL.

## Results (after the fix below)
25 users, 61 s: 6,564 requests (**108 per second**); 147 live streams opened, with 0 stream errors.

| Endpoint | Requests | p50 | p95 | Max | Within 2 s |
|---|---|---|---|---|---|
| `POST /shopping/sessions` (search) | 1,316 | 215 ms | 307 ms | 553 ms | 100% |
| `POST /shopping/sessions/{id}/refine` | 991 | 196 ms | 271 ms | 403 ms | 100% |
| `GET /shopping/sessions/{id}/progress` | 1,316 | 163 ms | 284 ms | 410 ms | 100% |
| `GET /shopping/sessions` (past requests) | 991 | 142 ms | 211 ms | 373 ms | 100% |
| `POST /shopping/checkouts/{id}/mandate-contents` | 325 | 307 ms | 396 ms | 502 ms | 100% |
| `POST /shopping/checkouts/{id}/checkout-mandate` | 325 | 325 ms | 442 ms | 565 ms | 100% |
| `POST /merchant/carts` | 325 | 186 ms | 271 ms | 365 ms | 100% |
| `POST /merchant/checkouts/{cart}` | 325 | 264 ms | 350 ms | 436 ms | 100% |
| `POST /wallet/reviews/{id}/approve` | 325 | 344 ms | 456 ms | 530 ms | 100% |
| `POST /wallet/payments` (Bank payment and order) | 325 | 484 ms | 687 ms | 963 ms | 100% |
| Live stream: time to its first event | 147 | 249 ms | 429 ms | 623 ms | n/a |

p50 is the typical time; p95 means 95% of requests were faster than that.

## What the test found and fixed
- **The first run also passed:** 100% within 2 s, p95 600 ms, 68 requests per second.
- **The finding:** the past-requests list returned **every** session ever created. After that run it held 1,073 sessions, about **437 KB per response**, and the Activity page asks for it every 4 seconds. It would keep growing during a long demo.
- **The fix:** `GET /shopping/sessions` now returns the **newest 50** by default, with a `limit` of 1–500.
- **Re-run on the same, larger database** (2,389 sessions by the end):
  - the response is about 20 KB;
  - the list is about 3× faster (p50 389 → 142 ms);
  - overall throughput rose from 68 to 108 requests per second;
  - p95 fell from 600 to 426 ms.

## Limits (for the viva)
- **Measured in a development container, not on Choreo.** Choreo adds its gateway and network time, and its container size may differ. Repeat the test against the deployed URL (`--base https://…/choreo-apis/…`) once it's deployed.
- **AI reading was off.** NFR-04 covers non-LLM requests only. With AI reading on, a new search adds the AI's response time, about 1–5 s.
- **Each open live stream uses one server worker thread.** That's fine at 25 users (147 streams, no errors). Far more users would need several API processes, or a message broker for the streams.
