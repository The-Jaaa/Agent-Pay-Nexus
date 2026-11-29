import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { Assistant } from "./pages/Shopper";
import { AppProvider } from "./ui";

const sony = { id: "product-sony", merchant_id: "merchant-demo", name: "Sony WH-CH720N", description: "Wireless noise-cancelling headphones", price: 128, currency: "USD", stock: 12 };
const jbl = { id: "product-jbl", merchant_id: "merchant-demo", name: "JBL Tune 770NC", description: "Adaptive noise-cancelling headphones", price: 99, currency: "USD", stock: 8 };
const session = (extra: object) => ({
  id: "session_1", trace_id: "trace_1", status: "offers_ready", budget: 150, query: "headphones", quantity: 1, total_matches: 2,
  suggestion: null, understood: "headphones; total up to $150.00", constraints: { keywords: ["headphones"], sort: "relevance" }, products: [sony, jbl], ...extra,
});

const calls: { url: string; body: unknown }[] = [];
function reply(url: string, body: Record<string, unknown>) {
  if (url.endsWith("/shopping/sessions")) {
    return String(body.query).includes("garden")
      ? session({ id: "session_2", status: "no_matches", products: [], query: body.query, constraints: { keywords: ["garden", "hose"] },
          suggestion: { reason: "not_sold", examples: ["Keychron K2", "JBL Tune 770NC", "Sony WH-CH720N"] } })
      : session({ query: body.query });
  }
  if (url.endsWith("/refine")) {
    return body.message === "Cheaper"
      ? { refined: true, ...session({ understood: "headphones; total up to $127.99; cheapest first", constraints: { keywords: ["headphones"], sort: "price_low", max_price: "127.99" }, products: [jbl], query: "Cheaper" }) }
      : { refined: false };
  }
  return [];
}

beforeEach(() => {
  localStorage.clear();
  calls.length = 0;
  vi.stubGlobal("fetch", vi.fn(async (url: string, init?: RequestInit) => {
    const body = init?.body ? JSON.parse(String(init.body)) : {};
    calls.push({ url, body });
    return { ok: true, status: 200, json: async () => reply(url, body) };
  }));
});
afterEach(() => cleanup());

const send = (text: string) => {
  fireEvent.change(screen.getByLabelText("Shopping request"), { target: { value: text } });
  fireEvent.click(screen.getByRole("button", { name: "Send request" }));
};

describe("Shopping assistant conversation", () => {
  it("refines the latest search with a follow-up instead of starting a new one", async () => {
    render(<AppProvider><Assistant /></AppProvider>);
    send("headphones");
    expect(await screen.findByText(/I understood:/)).toHaveTextContent("headphones; total up to $150.00");
    fireEvent.click(await screen.findByRole("button", { name: "Cheaper" }));
    expect(await screen.findByText(/Refined:/)).toHaveTextContent("cheapest first");
    expect(calls.filter((c) => c.url.endsWith("/refine"))).toHaveLength(1);
    expect(calls.filter((c) => c.url.endsWith("/shopping/sessions"))).toHaveLength(1);
    expect(screen.getAllByText("Lowest price")).toHaveLength(1);
  });

  it("exposes the conversation and the checkout summary to screen readers (NFR-08)", async () => {
    render(<AppProvider><Assistant /></AppProvider>);
    const log = screen.getByRole("log", { name: "Conversation with the shopping agent" });
    expect(log).toHaveAttribute("aria-live", "polite");
    expect(screen.getByRole("heading", { level: 2, name: "Conversation with the shopping agent" })).toBeInTheDocument();
    expect(screen.getByRole("complementary", { name: "Checkout summary" })).toBeInTheDocument();
    expect(screen.getByLabelText("Shopping request")).toBeInTheDocument();
    expect(screen.getByLabelText("Budget in USD")).toBeInTheDocument();
    send("headphones");
    expect((await screen.findAllByRole("heading", { level: 3, name: "Sony WH-CH720N" })).length).toBeGreaterThan(0);  // offers are h3 under the h2
  });

  it("shows when the request was read by AI", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => ({ ok: true, status: 200, json: async () => session({ constraints: { keywords: ["headphones"], interpreter: "ai" } }) })));
    render(<AppProvider><Assistant /></AppProvider>);
    send("something to listen to music");
    expect(await screen.findByText("Read by AI")).toBeInTheDocument();
  });

  it("starts a new search when the follow-up is a new request", async () => {
    render(<AppProvider><Assistant /></AppProvider>);
    send("headphones");
    await screen.findByText(/I understood:/);
    send("garden hose");
    expect(await screen.findByText(/doesn't sell/)).toBeInTheDocument();
    expect(calls.map((c) => c.url.split("/api")[1])).toEqual(["/shopping/sessions", "/shopping/sessions/session_1/refine", "/shopping/sessions"]);
    expect(screen.getByRole("button", { name: "Keychron K2" })).toBeInTheDocument();  // suggested instead
  });
});
