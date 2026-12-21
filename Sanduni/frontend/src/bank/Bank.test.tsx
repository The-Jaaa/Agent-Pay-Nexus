import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { Bank } from "./Bank";

const today = new Date().toISOString();
const account = {
  id: "account-demo",
  masked_number: "•••• 4242",
  balance: "372.00",
  limit: "250.00",
  daily_limit: "500.00",
  currency: "USD",
  status: "active",
};
const decisions = [
  {
    id: "payment_decl01",
    checkout_id: "checkout_k",
    amount: "89.00",
    outcome: "declined",
    reason: "insufficient_funds",
    idempotency_key: "key-2",
    receipt_reference: null,
  },
  {
    id: "payment_appr01",
    checkout_id: "checkout_s",
    amount: "128.00",
    outcome: "approved",
    reason: null,
    idempotency_key: "key-1",
    receipt_reference: "RCP-1",
  },
];
const ledger = [
  {
    id: "ledger_1",
    transaction_id: "payment_appr01",
    amount: "128.00",
    balance_after: "372.00",
    created_at: today,
  },
];

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

function mockApi() {
  const payloads: Record<string, unknown> = {
    "/bank/accounts": [account],
    "/bank/transactions": decisions,
    "/bank/ledger": ledger,
  };
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string) => ({ ok: true, json: async () => payloads[new URL(url).pathname.slice(4)] })),
  );
}

describe("Mock Bank account", () => {
  it("shows today's spending, the latest receipt and every decision", async () => {
    mockApi();
    render(<Bank inspector={false} />);
    expect(await screen.findByText("Receipt RCP-1")).toBeInTheDocument();
    expect(screen.getByRole("meter", { name: "Daily spending" })).toHaveAttribute("aria-valuenow", "128");
    expect(screen.getByText(/\$372.00 left today/)).toBeInTheDocument();
    const list = screen.getByRole("list", { name: "Recent payment decisions" });
    expect(within(list).getByText("Declined · Insufficient funds")).toBeInTheDocument();
    expect(within(list).getByText("No debit")).toBeInTheDocument();
  });
});

describe("Mock Bank authorization", () => {
  it("shows where the bank stopped and that later checks did not run", async () => {
    mockApi();
    render(<Bank inspector={false} />);
    fireEvent.click(screen.getByRole("button", { name: "Authorization & ledger" }));
    const checks = within(await screen.findByRole("list", { name: "Authorization checks" })).getAllByRole(
      "listitem",
    );
    expect(checks.map((item) => item.className)).toEqual([
      "passed",
      "passed",
      "passed",
      "passed",
      "passed",
      "failed",
    ]);
    expect(screen.getAllByRole("table")).toHaveLength(2);
  });
});
