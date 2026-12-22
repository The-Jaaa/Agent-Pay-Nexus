import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { Audit } from "./Audit";

const health = {
  "shopping-agent": { status: "healthy", owner: "Jayalath", response_time_ms: 2 },
  "mock-bank": { status: "healthy", owner: "Kamburawala", response_time_ms: 3 },
};
const at = (second: number) => `2030-01-01T00:00:0${second}Z`;
const events = [
  {
    id: "e5",
    trace_id: "trace_b",
    component: "mock-bank",
    event_type: "payment.authorization",
    outcome: "declined",
    created_at: "2030-01-01T00:00:04.000001Z",
    transaction_id: "payment_1",
    details: { reason: "insufficient_funds" },
  },
  {
    id: "e4",
    trace_id: "trace_b",
    component: "shopping-agent",
    event_type: "shopping.session.created",
    outcome: "success",
    created_at: at(4),
    details: { session_id: "session_b" },
  },
  {
    id: "e3",
    trace_id: "trace_c",
    component: "shopping-agent",
    event_type: "shopping.request.clarification_requested",
    outcome: "pending",
    created_at: at(3),
    details: { session_id: "session_c" },
  },
  {
    id: "e2",
    trace_id: "trace_a",
    component: "merchant",
    event_type: "order.completed",
    outcome: "success",
    created_at: at(2),
    details: { order_id: "order_1" },
  },
  {
    id: "e1",
    trace_id: "trace_admin",
    component: "audit",
    event_type: "admin.scenario.prepared",
    outcome: "success",
    created_at: at(1),
    details: { scenario: "B" },
  },
];

function mockApi() {
  const calls: { path: string; method: string; token: string | null }[] = [];
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string, options: RequestInit = {}) => {
      const path = new URL(url).pathname.slice(4);
      calls.push({
        path,
        method: options.method ?? "GET",
        token: new Headers(options.headers).get("X-Admin-Token"),
      });
      const payloads: Record<string, unknown> = {
        "/audit/events": events,
        "/audit/health": health,
        "/bank/accounts": [{ balance: "40.00", limit: "250.00", daily_limit: "500.00" }],
        "/merchant/products": [],
        "/merchant/checkouts": [],
        "/admin/scenarios/C": { prepared: true },
      };
      return { ok: true, json: async () => payloads[path] };
    }),
  );
  return calls;
}

async function open() {
  render(<Audit />);
  fireEvent.change(screen.getByLabelText("Demo administrator token"), { target: { value: "secret-token" } });
  fireEvent.click(screen.getByRole("button", { name: "Open audit console" }));
  await screen.findByRole("button", { name: "Transaction trace" });
}

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe("Audit console", () => {
  it("groups events into traces and shows the failed step", async () => {
    mockApi();
    await open();
    const traces = within(screen.getByRole("list", { name: "Traces" })).getAllByRole("listitem");
    expect(traces.map((item) => item.querySelector("code")?.textContent)).toEqual([
      "trace_b",
      "trace_c",
      "trace_a",
    ]);
    expect(screen.getByText("A step failed")).toBeInTheDocument();
    const timeline = within(screen.getByRole("list", { name: "Event timeline" })).getAllByRole("listitem");
    expect(timeline.map((item) => item.querySelector("strong")?.textContent)).toEqual([
      "Shopping request captured",
      "Payment authorization",
    ]);
    fireEvent.change(screen.getByLabelText("Search by trace, transaction or session ID"), {
      target: { value: "session_c" },
    });
    expect(within(screen.getByRole("list", { name: "Traces" })).getAllByRole("listitem")).toHaveLength(1);
  });

  it("lists rejections, including unclear shopping requests", async () => {
    mockApi();
    await open();
    fireEvent.click(screen.getByRole("button", { name: "Health & rejections" }));
    const rows = within(screen.getByRole("table")).getAllByRole("row").slice(1);
    expect(rows.map((row) => (row as HTMLTableRowElement).cells[3].textContent)).toEqual([
      "insufficient funds",
      "no clear product, budget or quantity",
    ]);
  });

  it("loads a scenario with the administrator token", async () => {
    const calls = mockApi();
    await open();
    fireEvent.click(screen.getByRole("button", { name: "Demo controls" }));
    expect(await screen.findByText("Active")).toBeInTheDocument();
    expect(screen.getByText("Balance $40. The bank declines with no debit.").closest("li")).toHaveClass(
      "active",
    );
    fireEvent.click(screen.getByRole("button", { name: "Load scenario C" }));
    await vi.waitFor(() =>
      expect(
        calls.some(
          (call) =>
            call.path === "/admin/scenarios/C" && call.method === "POST" && call.token === "secret-token",
        ),
      ).toBe(true),
    );
  });
});
