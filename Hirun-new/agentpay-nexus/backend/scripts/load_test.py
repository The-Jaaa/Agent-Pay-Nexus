"""Load test for NFR-04: at 25 concurrent demo users, at least 95% of non-LLM API requests finish within 2 seconds.

Each simulated shopper runs this loop until the time is up:
    search -> "cheaper" follow-up -> timeline -> list of sessions, and every 3rd round a full purchase
    (cart -> checkout -> mandate content -> Wallet approval -> Merchant check -> Wallet payment -> timeline),
while keeping the live progress stream (Server-Sent Events) of its latest session open, like the Activity page.
AI request reading must be off (AGENT_LLM unset): this measures the non-LLM path.

Usage (API already running):
    python scripts/load_test.py --base http://localhost:8000/api --users 25 --seconds 60
Prints per-endpoint latency (p50/p95/max), the share under 2 s, errors, and PASS or FAIL. Exit code 1 on FAIL.
Only uses httpx (already a test dependency).
"""
from __future__ import annotations

import argparse
import random
import statistics
import threading
import time
from collections import defaultdict

import httpx

QUERIES = ["wireless noise cancelling headphones", "headphones under $150", "cheapest headphones", "wireless keyboard",
           "2 headphones", "earphones for my mum", "noise cancelling headphones", "mechanical keyboard"]
TARGET_SECONDS = 2.0
TARGET_SHARE = 0.95

lock = threading.Lock()
samples: dict[str, list[float]] = defaultdict(list)
failures: dict[str, int] = defaultdict(int)
stream_first_event: list[float] = []
stream_errors = 0


def timed(client: httpx.Client, name: str, method: str, url: str, **kwargs) -> httpx.Response | None:
    start = time.perf_counter()
    try:
        response = client.request(method, url, **kwargs)
    except httpx.HTTPError:
        with lock:
            failures[name] += 1
            samples[name].append(time.perf_counter() - start)
        return None
    elapsed = time.perf_counter() - start
    with lock:
        samples[name].append(elapsed)
        if response.status_code >= 500:
            failures[name] += 1
    return response


def watch_stream(base: str, holder: dict, stop: threading.Event) -> None:
    """Keep the Activity page's live stream open on the user's latest session; reopen it when the session changes."""
    global stream_errors
    with httpx.Client(timeout=httpx.Timeout(10.0, read=30.0)) as client:
        while not stop.is_set():
            session_id = holder.get("session")
            if not session_id:
                time.sleep(0.2)
                continue
            start = time.perf_counter()
            try:
                with client.stream("GET", f"{base}/shopping/sessions/{session_id}/events", params={"timeout": 20}) as response:
                    first = True
                    for line in response.iter_lines():
                        if first and line.startswith("event:"):
                            with lock:
                                stream_first_event.append(time.perf_counter() - start)
                            first = False
                        if stop.is_set() or holder.get("session") != session_id:
                            break
            except httpx.HTTPError:
                with lock:
                    stream_errors += 1
                time.sleep(0.5)


def shopper(base: str, user: int, deadline: float, stop: threading.Event) -> None:
    holder: dict = {}
    watcher = threading.Thread(target=watch_stream, args=(base, holder, stop), daemon=True)
    watcher.start()
    rounds = 0
    with httpx.Client(timeout=30.0) as client:
        while time.time() < deadline:
            rounds += 1
            session = timed(client, "POST /shopping/sessions", "POST", f"{base}/shopping/sessions",
                            json={"query": random.choice(QUERIES), "budget": 300})
            if session is None or session.status_code != 201:
                continue
            session_id = session.json()["id"]
            holder["session"] = session_id
            timed(client, "POST /shopping/sessions/{id}/refine", "POST", f"{base}/shopping/sessions/{session_id}/refine", json={"message": "cheaper"})
            timed(client, "GET /shopping/sessions/{id}/progress", "GET", f"{base}/shopping/sessions/{session_id}/progress")
            timed(client, "GET /shopping/sessions", "GET", f"{base}/shopping/sessions")
            if rounds % 3 == 0:
                purchase(client, base, user, rounds, holder)
    stop.set()


def purchase(client: httpx.Client, base: str, user: int, rounds: int, holder: dict) -> None:
    session = timed(client, "POST /shopping/sessions", "POST", f"{base}/shopping/sessions", json={"query": "headphones", "budget": 300})
    if session is None or session.status_code != 201:
        return
    session_id = session.json()["id"]
    holder["session"] = session_id
    cart = timed(client, "POST /merchant/carts", "POST", f"{base}/merchant/carts", json={"session_id": session_id, "product_id": "product-jbl", "quantity": 1})
    if cart is None or cart.status_code != 201:
        return
    checkout = timed(client, "POST /merchant/checkouts/{cart}", "POST", f"{base}/merchant/checkouts/{cart.json()['id']}")
    if checkout is None or checkout.status_code != 201:
        return
    checkout_id = checkout.json()["id"]
    timed(client, "POST /shopping/checkouts/{id}/mandate-contents", "POST", f"{base}/shopping/checkouts/{checkout_id}/mandate-contents")
    approval = timed(client, "POST /wallet/reviews/{id}/approve", "POST", f"{base}/wallet/reviews/{checkout_id}/approve", json={"credential_id": "credential-demo"})
    if approval is None or approval.status_code != 200:
        return
    timed(client, "POST /shopping/checkouts/{id}/checkout-mandate", "POST", f"{base}/shopping/checkouts/{checkout_id}/checkout-mandate")
    mandate = next(row for row in approval.json()["mandates"] if row["type"] == "PaymentMandate")
    timed(client, "POST /wallet/payments", "POST", f"{base}/wallet/payments", json={"payment_mandate_id": mandate["id"], "idempotency_key": f"load-{user}-{rounds}-{mandate['id']}"})
    timed(client, "GET /shopping/sessions/{id}/progress", "GET", f"{base}/shopping/sessions/{session_id}/progress")


def percentile(values: list[float], share: float) -> float:
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(share * len(ordered)))]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--base", default="http://localhost:8000/api")
    parser.add_argument("--users", type=int, default=25)
    parser.add_argument("--seconds", type=int, default=60)
    args = parser.parse_args()
    deadline = time.time() + args.seconds
    stops = [threading.Event() for _ in range(args.users)]
    threads = [threading.Thread(target=shopper, args=(args.base, user, deadline, stops[user])) for user in range(args.users)]
    started = time.time()
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    duration = time.time() - started
    all_times = [value for values in samples.values() for value in values]
    under = sum(value <= TARGET_SECONDS for value in all_times) / len(all_times) if all_times else 0
    errors = sum(failures.values())
    print(f"{args.users} users for {duration:.0f} s: {len(all_times)} requests ({len(all_times) / duration:.1f}/s), {errors} errors, "
          f"{len(stream_first_event)} live streams opened ({stream_errors} stream errors)")
    print(f"{'Endpoint':48} {'count':>6} {'p50 ms':>8} {'p95 ms':>8} {'max ms':>8} {'<2 s':>7} {'errors':>6}")
    for name, values in sorted(samples.items()):
        share = sum(v <= TARGET_SECONDS for v in values) / len(values)
        print(f"{name:48} {len(values):6} {1000 * statistics.median(values):8.0f} {1000 * percentile(values, 0.95):8.0f} "
              f"{1000 * max(values):8.0f} {100 * share:6.1f}% {failures[name]:6}")
    if stream_first_event:
        print(f"{'Live stream: time to first event':48} {len(stream_first_event):6} {1000 * statistics.median(stream_first_event):8.0f} "
              f"{1000 * percentile(stream_first_event, 0.95):8.0f} {1000 * max(stream_first_event):8.0f}")
    passed = under >= TARGET_SHARE and errors == 0
    print(f"All requests: p95 {1000 * percentile(all_times, 0.95):.0f} ms; {100 * under:.1f}% within {TARGET_SECONDS:.0f} s "
          f"(target {100 * TARGET_SHARE:.0f}%) -> {'PASS' if passed else 'FAIL'}")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
