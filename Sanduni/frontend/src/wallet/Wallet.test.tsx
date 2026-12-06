import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { Wallet } from "./Wallet";

const review = {
  id: "checkout_abc123", review_id: "review_1", trace_id: "trace_w", merchant_id: "merchant-demo", total: "128.00", currency: "USD",
  status: "pending_approval", approval_status: "pending", expires_at: "2099-01-01T00:10:00Z", merchant_evidence: "Merchant-signed Checkout JWT",
  checkout_hash: "3cfc5c23a73c7d66",
};
const mandates = [
  { id: "mandate_c1", type: "CheckoutMandate", checkout_id: "checkout_abc123", status: "user_authorized", signer_role: "TrustedSurface(UserAuthorized)", key_id: "trusted-surface-demo-key" },
  { id: "mandate_p1", type: "PaymentMandate", checkout_id: "checkout_abc123", status: "consumed", signer_role: "TrustedSurface(UserAuthorized)", key_id: "trusted-surface-demo-key" },
];

function mockApi(payloads: Record<string, unknown>) {
  const calls: { path: string; method: string; trace: string | null }[] = [];
  vi.stubGlobal("fetch", vi.fn(async (url: string, options: RequestInit = {}) => {
    const path = new URL(url).pathname.slice(4);
    calls.push({ path, method: options.method ?? "GET", trace: new Headers(options.headers).get("X-Trace-Id") });
    if (!(path in payloads)) return { ok: false, status: 404, json: async () => ({ detail: `No mock for ${path}` }) };
    return { ok: true, json: async () => payloads[path] };
  }));
  return calls;
}

afterEach(() => { cleanup(); vi.unstubAllGlobals(); });

describe("Secure Wallet review", () => {
  it("shows the exact terms and security checks, then completes the approval", async () => {
    const calls = mockApi({
      "/wallet/reviews": [review], "/wallet/mandates": [],
      "/wallet/reviews/review_1/approve": { mandate_verification: "accepted", payment_outcome: "approved", order: { status: "completed", order_id: "order_9" } },
    });
    render(<Wallet inspector={false} checkoutId="checkout_abc123" />);
    expect(await screen.findByText("$128.00", { selector: ".wallet-total" })).toBeInTheDocument();
    expect(screen.getByText("3/3 passed")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Approve exact terms" }));
    expect(await screen.findByRole("status")).toHaveTextContent("Order confirmed: order_9");
    const steps = within(screen.getByRole("list", { name: "Payment progress" })).getAllByRole("listitem");
    expect(steps.every(step => step.className === "done")).toBe(true);
    expect(calls.find(call => call.path.endsWith("/approve"))?.trace).toBe("trace_w");
  });

  it("marks the bank decline on the progress steps", async () => {
    mockApi({
      "/wallet/reviews": [review], "/wallet/mandates": [],
      "/wallet/reviews/review_1/approve": { mandate_verification: "accepted", payment_outcome: "declined", order: { status: "rejected", reason: "insufficient_funds" } },
    });
    render(<Wallet inspector={false} />);
    fireEvent.click(await screen.findByRole("button", { name: "Approve exact terms" }));
    expect(await screen.findByRole("status")).toHaveTextContent("Order rejected: insufficient funds.");
    const steps = within(screen.getByRole("list", { name: "Payment progress" })).getAllByRole("listitem").map(step => step.className);
    expect(steps).toEqual(["done", "done", "done", "failed", "failed"]);
  });

  it("rejects without signing anything", async () => {
    const calls = mockApi({ "/wallet/reviews": [review], "/wallet/mandates": [], "/wallet/reviews/review_1/reject": { status: "rejected" } });
    render(<Wallet inspector={false} />);
    fireEvent.click(await screen.findByRole("button", { name: "Reject purchase" }));
    expect(await screen.findByRole("status")).toHaveTextContent("Checkout rejected. No payment was submitted.");
    expect(calls.some(call => call.path.endsWith("/approve"))).toBe(false);
  });
});

describe("Mandate vault", () => {
  it("shows the mandate chain and filters issued mandates", async () => {
    mockApi({ "/wallet/reviews": [{ ...review, status: "approved", approval_status: "approved" }], "/wallet/mandates": mandates });
    render(<Wallet inspector={false} />);
    fireEvent.click(screen.getByRole("button", { name: "Mandate vault" }));
    const chain = await screen.findByRole("list", { name: "Mandate chain" });
    expect(within(chain).getByText("Signed by you on the trusted surface")).toBeInTheDocument();
    expect(within(chain).getByText("Used for payment · $128.00")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Paid" }));
    expect(within(screen.getByRole("table")).getAllByRole("row")).toHaveLength(2);
  });
});
