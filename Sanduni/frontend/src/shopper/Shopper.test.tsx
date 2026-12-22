import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { Shopper } from "./Shopper";
import { statusFromProgress } from "./model";

type Payloads = Record<string, unknown>;
type Call = { path: string; method: string; trace: string | null; body?: unknown };

const trace = "trace_shop";
const session = {
  id: "session_shop",
  trace_id: trace,
  status: "offers_ready",
  query: "2 headphones under 200",
  budget: "200.00",
  currency: "USD",
  understood: { keywords: ["headphones"], max_price: "200.00", quantity: 2 },
};
const offers = [
  {
    product_id: "product_jbl",
    name: "JBL Tune 770NC",
    price: "99.00",
    currency: "USD",
    stock: 8,
    category: "headphones",
    image_url: null,
  },
  {
    product_id: "product_sony",
    name: "Sony WH-CH720N",
    price: "128.00",
    currency: "USD",
    stock: 1,
    category: "headphones",
    image_url: null,
  },
];

function mockApi(payloads: Payloads) {
  const calls: Call[] = [];
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string, options: RequestInit = {}) => {
      const path = new URL(url).pathname.slice(4);
      calls.push({
        path,
        method: options.method ?? "GET",
        trace: new Headers(options.headers).get("X-Trace-Id"),
        body: options.body ? JSON.parse(String(options.body)) : undefined,
      });
      if (!(path in payloads))
        return { ok: false, status: 404, json: async () => ({ detail: `No mock for ${path}` }) };
      return { ok: true, json: async () => payloads[path] };
    }),
  );
  return calls;
}

beforeEach(() => sessionStorage.clear());
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe("Shopping Agent assistant", () => {
  it("fills an example without submitting and displays category artwork for a missing photo", async () => {
    const calls = mockApi({
      "/shopping/sessions": session,
      "/shopping/sessions/session_shop/offers": offers,
      "/shopping/sessions/session_shop/progress": [],
    });
    render(<Shopper onWallet={vi.fn()} />);
    fireEvent.click(screen.getByRole("button", { name: "Find headphones under $150" }));
    expect(screen.getByLabelText("Purchase request")).toHaveValue("Find headphones under $150");
    expect(screen.getByLabelText("Budget (USD)")).toHaveValue(150);
    expect(calls).toHaveLength(0);
    fireEvent.click(screen.getByRole("button", { name: "Find matching products" }));
    const list = await screen.findByRole("list", { name: /Offers for/ });
    expect(list.querySelector(".offer-art svg.lucide-headphones")).toBeInTheDocument();
  });

  it("shows what the agent understood, totals the selected offer and hands off to the Wallet", async () => {
    const calls = mockApi({
      "/shopping/sessions": session,
      "/shopping/sessions/session_shop/offers": offers,
      "/shopping/sessions/session_shop/progress": [],
      "/shopping/sessions/session_shop/select": {
        cart_id: "cart_1",
        checkout_id: "checkout_1",
        checkout_jwt: "jwt",
        expires_at: "2030-01-01T00:10:00Z",
      },
    });
    // Like the app shell, opening the Wallet unmounts the Shopper workspace straight away.
    const onWallet = vi.fn(() => cleanup());
    render(<Shopper onWallet={onWallet} />);

    fireEvent.click(screen.getByRole("button", { name: "Find matching products" }));
    expect(
      await screen.findByText(/I understood: headphones · total up to \$200.00 · quantity 2/),
    ).toBeInTheDocument();
    expect(screen.queryByText(/^Read by /)).not.toBeInTheDocument();
    expect(screen.getByRole("status")).toHaveTextContent("I found 2 matching items");

    // Sony has 1 unit in stock but the request needs 2.
    expect(screen.getByRole("button", { name: "Select Sony WH-CH720N" })).toBeDisabled();
    fireEvent.click(screen.getByRole("button", { name: "Select JBL Tune 770NC" }));

    const summary = screen.getByRole("complementary", { name: "Checkout summary" });
    expect(within(summary).getByText("$198.00")).toBeInTheDocument();
    expect(within(summary).getByText("Within your $200.00 limit ($2.00 to spare)")).toBeInTheDocument();

    fireEvent.click(within(summary).getByRole("button", { name: "Review & pay in Secure Wallet" }));
    await waitFor(() => expect(onWallet).toHaveBeenCalledWith("checkout_1"));

    // The hand-off is saved before the workspace switches to the Wallet.
    const saved = JSON.parse(sessionStorage.getItem("agentpay.shopper.v1") ?? "{}");
    expect(saved.requests[0]).toMatchObject({ checkoutId: "checkout_1", status: "awaiting_wallet_approval" });

    const select = calls.find((call) => call.path.endsWith("/select"));
    expect(select?.body).toEqual({ product_id: "product_jbl", quantity: 2 });
    expect(
      calls.filter((call) => call.path.includes("session_shop")).every((call) => call.trace === trace),
    ).toBe(true);
  });

  it("shows a lazy local product photo and the category label", async () => {
    const product = {
      ...offers[0],
      name: "Demo smartphone",
      category: "smartphones",
      image_url: "/catalogue/product-dj-121.webp",
    };
    mockApi({
      "/shopping/sessions": session,
      "/shopping/sessions/session_shop/offers": [product],
      "/shopping/sessions/session_shop/progress": [],
    });
    render(<Shopper onWallet={vi.fn()} />);
    fireEvent.click(screen.getByRole("button", { name: "Find matching products" }));
    const image = await screen.findByRole("img", { name: product.name });
    expect(image).toHaveAttribute("src", product.image_url);
    expect(image).toHaveAttribute("loading", "lazy");
    expect(screen.getByText("smartphones")).toHaveClass("offer-category");
    fireEvent.error(image);
    const card = screen.getByRole("list", { name: /Offers for/ }).querySelector("li")!;
    expect(within(card).queryByRole("img")).not.toBeInTheDocument();
    expect(card.querySelector(".offer-art")).toHaveTextContent("DE");
    expect(within(card).getByText(product.name)).toBeInTheDocument();
  });

  it.each([
    null,
    undefined,
    "https://example.test/catalogue/product.webp",
    "//example.test/catalogue/product.webp",
    "/catalogue/../unrelated.webp",
  ])("uses a placeholder for an absent or non-local photo (%s)", async (imageUrl) => {
    mockApi({
      "/shopping/sessions": session,
      "/shopping/sessions/session_shop/offers": [{ ...offers[0], image_url: imageUrl }],
      "/shopping/sessions/session_shop/progress": [],
    });
    render(<Shopper onWallet={vi.fn()} />);
    fireEvent.click(screen.getByRole("button", { name: "Find matching products" }));
    const list = await screen.findByRole("list", { name: /Offers for/ });
    expect(within(list).queryByRole("img")).not.toBeInTheDocument();
    expect(list.querySelector(".offer-art")).toHaveTextContent("JB");
  });

  it("shows the first 12 offers and expands all offers in their original order", async () => {
    const numerous = Array.from({ length: 14 }, (_, index) => ({
      ...offers[0],
      product_id: `product-test-${index + 1}`,
      name: `Offer ${index + 1}`,
      price: (10 + index).toFixed(2),
    }));
    mockApi({
      "/shopping/sessions": session,
      "/shopping/sessions/session_shop/offers": numerous,
      "/shopping/sessions/session_shop/progress": [],
    });
    render(<Shopper onWallet={vi.fn()} />);
    fireEvent.click(screen.getByRole("button", { name: "Find matching products" }));
    const list = await screen.findByRole("list", { name: /Offers for/ });
    expect(within(list).getAllByRole("listitem")).toHaveLength(12);
    expect(within(list).queryByRole("button", { name: "Select Offer 13" })).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Show all 14 offers" }));
    expect(
      within(list)
        .getAllByRole("button")
        .map((button) => button.getAttribute("aria-label")),
    ).toEqual(numerous.map((offer) => `Select ${offer.name}`));
    fireEvent.click(within(list).getByRole("button", { name: "Select Offer 14" }));
    expect(
      within(screen.getByRole("complementary", { name: "Checkout summary" })).getByText("Offer 14"),
    ).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Show first 12 offers" }));
    expect(within(list).getAllByRole("listitem")).toHaveLength(12);
  });

  it.each([
    { source: "gemini", route: "gateway", label: "Read by Gemini via WSO2 AI Gateway" },
    { source: "gemini", route: "direct", label: "Read by Gemini" },
    { source: "gemini", route: undefined, label: "Read by Gemini" },
    { source: "rules", route: "gateway", label: "Read by rules" },
  ])("shows $label in the Assistant and Activity ($route)", async ({ source, route, label }) => {
    mockApi({
      "/shopping/sessions": { ...session, interpreted_by: source, llm_route: route },
      "/shopping/sessions/session_shop/offers": offers,
      "/shopping/sessions/session_shop/progress": [],
    });
    render(<Shopper onWallet={vi.fn()} />);
    fireEvent.click(screen.getByRole("button", { name: "Find matching products" }));
    expect(await screen.findByText(label)).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Activity" }));
    expect(screen.getByText(label)).toBeInTheDocument();
  });

  it("asks for clarification instead of searching when the request is unclear", async () => {
    const calls = mockApi({
      "/shopping/sessions": {
        ...session,
        status: "clarification_required",
        understood: { keywords: [], max_price: "200.00", quantity: 1 },
        clarification: "Specify a product, a positive budget, and a quantity from 1 to 10.",
      },
      "/shopping/sessions/session_shop/progress": [
        { step: "clarification_required", message: "Specify a product", created_at: "2030-01-01T00:00:00Z" },
      ],
    });
    render(<Shopper onWallet={vi.fn()} />);
    fireEvent.click(screen.getByRole("button", { name: "Find matching products" }));
    expect(await screen.findByRole("status")).toHaveTextContent("Specify a product, a positive budget");
    expect(calls.some((call) => call.path.endsWith("/offers"))).toBe(false);
    expect(screen.queryByRole("list", { name: /Offers for/ })).not.toBeInTheDocument();
  });

  it("explains when the catalogue has no match", async () => {
    mockApi({
      "/shopping/sessions": {
        ...session,
        understood: { keywords: ["garden", "hose"], max_price: "200.00", quantity: 1 },
      },
      "/shopping/sessions/session_shop/offers": [],
      "/shopping/sessions/session_shop/progress": [],
    });
    render(<Shopper onWallet={vi.fn()} />);
    fireEvent.click(screen.getByRole("button", { name: "Find matching products" }));
    expect(await screen.findByRole("status")).toHaveTextContent(
      "No product in the Merchant catalogue matches garden, hose within $200.00",
    );
    fireEvent.click(screen.getByRole("button", { name: "Activity" }));
    expect(
      await screen.findByText("No offer matched this request. Start a new request in the Assistant."),
    ).toBeInTheDocument();
    expect(within(screen.getByRole("table")).getByText("No match")).toBeInTheDocument();
  });

  it("shows the server's error message when the request fails", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => ({
        ok: false,
        status: 409,
        json: async () => ({ detail: "Trace already in use", code: "trace_in_use" }),
      })),
    );
    render(<Shopper onWallet={vi.fn()} />);
    fireEvent.click(screen.getByRole("button", { name: "Find matching products" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("Trace already in use");
  });
});

describe("Shopping Agent activity", () => {
  function seed(status: string, extra: object = {}) {
    sessionStorage.setItem(
      "agentpay.shopper.v1",
      JSON.stringify({
        currentId: "session_shop",
        requests: [
          {
            session,
            offers,
            selected: offers[0],
            checkoutId: "checkout_1",
            status,
            createdAt: "2030-01-01T00:00:00Z",
            ...extra,
          },
        ],
      }),
    );
  }

  it("reports a rejection made in the Secure Wallet (nothing paid)", async () => {
    seed("awaiting_wallet_approval");
    mockApi({
      "/shopping/sessions/session_shop/progress": [
        {
          step: "catalogue_search",
          message: "Merchant catalogue returned 2 matching offers",
          created_at: "2030-01-01T00:00:01Z",
        },
        {
          step: "wallet_handoff",
          message: "Merchant-signed checkout sent to Secure Wallet",
          created_at: "2030-01-01T00:00:02Z",
        },
        {
          step: "checkout_rejected",
          message: "Checkout decision: rejected",
          created_at: "2030-01-01T00:00:03Z",
        },
      ],
    });
    render(<Shopper onWallet={vi.fn()} />);
    expect(
      await screen.findByText("You rejected this checkout in the Secure Wallet. Nothing was paid."),
    ).toBeInTheDocument();
    const steps = screen.getByRole("list", { name: "Agent activity" });
    expect(
      within(steps)
        .getAllByRole("listitem")
        .map((item) => item.querySelector("strong")?.textContent),
    ).toEqual(["Merchant catalogue searched", "Checkout sent to Secure Wallet", "Checkout rejected"]);
    expect(within(screen.getByRole("table")).getByText("Rejected")).toBeInTheDocument();
  });

  it("explains why the bank declined the payment", async () => {
    seed("approved_for_payment");
    const reason = "The bank declined the payment: it would exceed the account's daily spending limit.";
    mockApi({
      "/shopping/sessions/session_shop/progress": [
        {
          step: "checkout_accepted",
          message: "Checkout decision: accepted",
          created_at: "2030-01-01T00:00:03Z",
        },
        { step: "payment_rejected", message: reason, created_at: "2030-01-01T00:00:04Z" },
      ],
    });
    render(<Shopper onWallet={vi.fn()} />);
    expect(await screen.findByText(`${reason} No order was created.`)).toBeInTheDocument();
    expect(
      within(screen.getByRole("list", { name: "Agent activity" })).getByText(reason),
    ).toBeInTheDocument();
  });

  it("offers to reopen the Wallet while approval is pending and confirms a completed order", async () => {
    seed("awaiting_wallet_approval");
    mockApi({
      "/shopping/sessions/session_shop/progress": [
        {
          step: "wallet_handoff",
          message: "Merchant-signed checkout sent to Secure Wallet",
          created_at: "2030-01-01T00:00:02Z",
        },
      ],
    });
    const onWallet = vi.fn();
    render(<Shopper onWallet={onWallet} />);
    fireEvent.click(await screen.findByRole("button", { name: "Open Secure Wallet" }));
    expect(onWallet).toHaveBeenCalledWith("checkout_1");

    cleanup();
    mockApi({
      "/shopping/sessions/session_shop/progress": [
        { step: "wallet_handoff", message: "sent", created_at: "2030-01-01T00:00:02Z" },
        {
          step: "checkout_accepted",
          message: "Checkout decision: accepted",
          created_at: "2030-01-01T00:00:03Z",
        },
        { step: "completed", message: "Order completed", created_at: "2030-01-01T00:00:04Z" },
      ],
    });
    render(<Shopper onWallet={onWallet} />);
    expect(await screen.findByText(/Order completed. The bank approved the payment/)).toBeInTheDocument();
  });

  it("keeps past requests after the workspace is reopened", async () => {
    seed("completed");
    mockApi({ "/shopping/sessions/session_shop/progress": [] });
    render(<Shopper onWallet={vi.fn()} />);
    const table = await screen.findByRole("table");
    expect(within(table).getByText("2 headphones under 200")).toBeInTheDocument();
    expect(within(table).getByText("JBL Tune 770NC · $198.00")).toBeInTheDocument();
  });
});

describe("statusFromProgress", () => {
  it("follows the latest recognised step and ignores unknown ones", () => {
    const row = (step: string) => ({ step, message: "", created_at: "" });
    expect(statusFromProgress("offers_ready", [])).toBe("offers_ready");
    expect(statusFromProgress("offers_ready", [row("wallet_handoff")])).toBe("awaiting_wallet_approval");
    expect(
      statusFromProgress("offers_ready", [
        row("wallet_handoff"),
        row("checkout_accepted"),
        row("payment_rejected"),
      ]),
    ).toBe("payment_rejected");
    expect(statusFromProgress("completed", [row("something_new")])).toBe("completed");
  });
});
