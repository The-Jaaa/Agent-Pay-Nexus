import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { Merchant } from "./Merchant";

const products = [
  { id: "product-keyboard", name: "Keychron K2", description: "Keyboard", price: "89.00", currency: "USD", stock: 5 },
  { id: "product-jbl", name: "JBL Tune 770NC", description: "Headphones", price: "99.00", currency: "USD", stock: 0 },
  { id: "product-sony", name: "Sony WH-CH720N", description: "Headphones", price: "128.00", currency: "USD", stock: 12 },
];
const checkouts = [
  { id: "checkout_open01", total: "128.00", currency: "USD", status: "pending_approval", approval_status: null, expires_at: "2099-01-01T00:00:00Z", merchant_evidence: "JWT", merchant_id: "merchant-demo" },
  { id: "checkout_old002", total: "99.00", currency: "USD", status: "pending_approval", approval_status: null, expires_at: "2000-01-01T00:00:00Z", merchant_evidence: "JWT" },
  { id: "checkout_done03", total: "89.00", currency: "USD", status: "completed", approval_status: "approved", expires_at: "2000-01-01T00:00:00Z", merchant_evidence: "JWT" },
];
const orders = [{ id: "order_abc", checkout_id: "checkout_done03", status: "completed", completed_at: "2030-01-01T00:00:00Z" }];

function mockApi(payloads: Record<string, unknown>) {
  const calls: string[] = [];
  vi.stubGlobal("fetch", vi.fn(async (url: string) => {
    const { pathname, search } = new URL(url);
    const path = pathname.slice(4);
    calls.push(path + search);
    const key = path + search in payloads ? path + search : path;
    return { ok: true, json: async () => payloads[key] };
  }));
  return calls;
}

afterEach(() => { cleanup(); vi.unstubAllGlobals(); });

describe("Merchant storefront", () => {
  it("shows stock states and only checkouts still holding a price", async () => {
    mockApi({ "/merchant/products": products, "/merchant/checkouts": checkouts, "/merchant/orders": orders });
    render(<Merchant />);
    const catalogue = await screen.findByRole("list", { name: "Catalogue" });
    expect(within(catalogue).getByText("Low stock · 5")).toBeInTheDocument();
    expect(within(catalogue).getByText("Out of stock")).toBeInTheDocument();
    const open = screen.getByRole("list", { name: "Open checkouts" });
    expect(within(open).getAllByRole("listitem")).toHaveLength(1);
    expect(within(open).getByText("#OPEN01")).toBeInTheDocument();
  });

  it("searches the same catalogue the Shopping Agent uses", async () => {
    const calls = mockApi({ "/merchant/products": products, "/merchant/checkouts": [], "/merchant/orders": [],
      "/merchant/products?q=sony": [products[2]] });
    render(<Merchant />);
    await screen.findByRole("list", { name: "Catalogue" });
    fireEvent.change(screen.getByLabelText("Search catalogue"), { target: { value: "sony" } });
    fireEvent.click(screen.getByRole("button", { name: "Search" }));
    expect(await screen.findByText(/Results for “sony” · 1 product/)).toBeInTheDocument();
    expect(calls).toContain("/merchant/products?q=sony");
  });
});

describe("Merchant inventory and orders", () => {
  it("totals revenue from completed orders and filters stock", async () => {
    mockApi({ "/merchant/products": products, "/merchant/checkouts": checkouts, "/merchant/orders": orders });
    render(<Merchant />);
    fireEvent.click(screen.getByRole("button", { name: "Inventory & orders" }));
    expect(await screen.findByText("1 out of stock")).toBeInTheDocument();
    expect(screen.getAllByText("$89.00").length).toBeGreaterThan(0);
    fireEvent.click(screen.getByRole("button", { name: "Out of stock" }));
    const inventory = screen.getAllByRole("table").at(-1)!;
    expect(within(inventory).getAllByRole("row")).toHaveLength(2);
    expect(within(inventory).getByText("JBL Tune 770NC")).toBeInTheDocument();
  });
});
