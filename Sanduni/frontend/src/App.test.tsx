import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import App from "./App";

vi.stubGlobal("fetch", vi.fn(async () => ({ ok: true, json: async () => [] })));

describe("AgentPay Nexus shell", () => {
  beforeEach(() => { sessionStorage.clear(); localStorage.clear(); });

  it("shows all five owned workspaces", () => {
    render(<App />);
    for (const label of ["Shopper", "Secure Wallet", "Merchant", "Mock Bank", "Audit Console"]) {
      expect(screen.getByRole("button", { name: label })).toBeInTheDocument();
    }
  });

  it("shows technical explanations only when Inspector is enabled", () => {
    cleanup();
    render(<App />);
    const explanation = "Describe what you need, for example “2 headphones under $200”. The agent finds offers but cannot pay. Only you can approve a purchase, in the Secure Wallet.";
    expect(screen.queryByText(explanation)).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Inspector Off" }));
    expect(screen.getByText(explanation)).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Inspector On" }));
    expect(screen.queryByText(explanation)).not.toBeInTheDocument();
  });

  it("toggles the document theme and remembers the selection on remount", () => {
    cleanup();
    const { unmount } = render(<App />);
    expect(document.documentElement.dataset.theme).toBe("dark");
    fireEvent.click(screen.getByRole("button", { name: "Switch to light theme" }));
    expect(document.documentElement.dataset.theme).toBe("light");
    expect(localStorage.getItem("agentpay.theme")).toBe("light");
    unmount();
    render(<App />);
    expect(document.documentElement.dataset.theme).toBe("light");
    fireEvent.click(screen.getByRole("button", { name: "Switch to dark theme" }));
    expect(document.documentElement.dataset.theme).toBe("dark");
    expect(localStorage.getItem("agentpay.theme")).toBe("dark");
  });

  it("carries the session trace through shopping and confirms the order in Wallet", async () => {
    cleanup();
    const trace = "trace_demo";
    const calls: Array<{ path: string; trace: string | null }> = [];
    const payloads: Record<string, unknown> = {
      "/shopping/sessions": { id: "session_demo", trace_id: trace, status: "offers_ready", query: "headphones", budget: "150.00",
        currency: "USD", understood: { keywords: ["headphones"], max_price: "150.00", quantity: 1 } },
      "/shopping/sessions/session_demo/offers": [{ product_id: "product_demo", name: "Headphones", price: "128.00", currency: "USD", stock: 4 }],
      "/shopping/sessions/session_demo/progress": [],
      "/shopping/sessions/session_demo/select": { checkout_id: "checkout_demo" },
      "/wallet/reviews": [{ id: "checkout_demo", review_id: "review_demo", trace_id: trace, approval_status: "pending",
        merchant_id: "merchant-demo", merchant_evidence: "Verified checkout", expires_at: "2030-01-15T10:10:00Z", total: "128.00" }],
      "/wallet/mandates": [],
      "/wallet/reviews/review_demo/approve": { payment_outcome: "approved", order: { status: "completed", order_id: "order_demo" } },
    };
    vi.stubGlobal("fetch", vi.fn(async (url: string, options: RequestInit) => {
      const path = new URL(url).pathname.slice(4);
      calls.push({ path, trace: new Headers(options.headers).get("X-Trace-Id") });
      if (!(path in payloads)) throw new Error(`Unexpected request to ${path}`);
      return { ok: true, json: async () => payloads[path] };
    }));

    render(<App />);
    fireEvent.click(screen.getByRole("button", { name: "Find matching products" }));
    fireEvent.click(await screen.findByRole("button", { name: "Select Headphones" }));
    fireEvent.click(screen.getByRole("button", { name: "Review & pay in Secure Wallet" }));
    fireEvent.click(await screen.findByRole("button", { name: "Approve exact terms" }));
    expect(await screen.findByRole("status")).toHaveTextContent("Order confirmed: order_demo");
    expect(calls.filter(call => call.path.includes("session_demo") || call.path.endsWith("/approve"))
      .every(call => call.trace === trace)).toBe(true);
    expect(calls.some(call => call.path.startsWith("/bank/"))).toBe(false);
  });
});
