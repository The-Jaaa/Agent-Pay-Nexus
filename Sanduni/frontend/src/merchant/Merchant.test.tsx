import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { Merchant } from "./Merchant";

const products = [
  { id: "product-keyboard", name: "Keychron K2", description: "Keyboard", price: "89.00", currency: "USD", stock: 5, category: "keyboards", image_url: null },
  { id: "product-jbl", name: "JBL Tune 770NC", description: "Headphones", price: "99.00", currency: "USD", stock: 0, category: "headphones", image_url: null },
  { id: "product-sony", name: "Sony WH-CH720N", description: "Headphones", price: "128.00", currency: "USD", stock: 12, category: "headphones", image_url: null },
];
const categories = [
  { slug: "headphones", label: "Headphones", count: 2 },
  { slug: "keyboards", label: "Keyboards", count: 1 },
];
const largeProducts = [...products, ...Array.from({ length: 26 }, (_, i) => ({
  id: `product-dj-${i + 1}`, name: `Demo product ${i + 1}`, description: "Demo sample",
  price: "20.00", currency: "USD", stock: 10, category: i < 25 ? "beauty" : "groceries",
  image_url: `/catalogue/product-dj-${i + 1}.webp`,
}))];
const largeCategories = [
  { slug: "beauty", label: "Beauty", count: 25 },
  { slug: "groceries", label: "Groceries", count: 1 },
  ...categories,
];
const checkouts = [
  { id: "checkout_open01", total: "128.00", currency: "USD", status: "pending_approval", approval_status: null, expires_at: "2099-01-01T00:00:00Z", merchant_evidence: "JWT", merchant_id: "merchant-demo" },
  { id: "checkout_old002", total: "99.00", currency: "USD", status: "pending_approval", approval_status: null, expires_at: "2000-01-01T00:00:00Z", merchant_evidence: "JWT" },
  { id: "checkout_done03", total: "89.00", currency: "USD", status: "completed", approval_status: "approved", expires_at: "2000-01-01T00:00:00Z", merchant_evidence: "JWT" },
];
const orders = [{ id: "order_abc", checkout_id: "checkout_done03", status: "completed", completed_at: "2030-01-01T00:00:00Z" }];

function mockApi(payloads: Record<string, unknown>) {
  const calls: string[] = [];
  const responses = { "/merchant/categories": categories, ...payloads };
  vi.stubGlobal("fetch", vi.fn(async (url: string) => {
    const { pathname, search } = new URL(url);
    const path = pathname.slice(4);
    calls.push(path + search);
    const key = path + search in responses ? path + search : path;
    return { ok: true, json: async () => (responses as Record<string, unknown>)[key] };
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

  it("renders local lazy thumbnails, falls back on image failure and filters and pages the catalogue", async () => {
    const calls = mockApi({ "/merchant/products": largeProducts, "/merchant/categories": largeCategories,
      "/merchant/checkouts": [], "/merchant/orders": [] });
    render(<Merchant />);
    const catalogue = await screen.findByRole("list", { name: "Catalogue" });
    const image = within(catalogue).getByRole("img", { name: "Demo product 1" });
    expect(image).toHaveAttribute("src", "/catalogue/product-dj-1.webp");
    expect(image).toHaveAttribute("loading", "lazy");
    fireEvent.error(image);
    expect(within(catalogue).queryByRole("img", { name: "Demo product 1" })).not.toBeInTheDocument();
    expect(within(catalogue).getByText("Demo product 1")).toBeInTheDocument();
    expect(within(catalogue).getAllByRole("listitem")).toHaveLength(24);
    expect(screen.getByText("Showing 1–24 of 29")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Previous" })).toBeDisabled();
    fireEvent.click(screen.getByRole("button", { name: "Next" }));
    expect(screen.getByText("Showing 25–29 of 29")).toBeInTheDocument();
    expect(within(catalogue).getAllByRole("listitem")).toHaveLength(5);
    expect(screen.getByRole("button", { name: "Next" })).toBeDisabled();
    fireEvent.click(screen.getByRole("button", { name: "Beauty (25)" }));
    expect(screen.getByText("Showing 1–24 of 25")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Next" }));
    expect(within(catalogue).getAllByRole("listitem")).toHaveLength(1);
    expect(screen.getByText("Showing 25–25 of 25")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Previous" }));
    expect(within(catalogue).getAllByRole("listitem")).toHaveLength(24);
    expect(calls).toContain("/merchant/categories");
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

  it("keeps summary counts across inventory paging, category filters and search", async () => {
    const calls = mockApi({ "/merchant/products": largeProducts, "/merchant/categories": largeCategories,
      "/merchant/checkouts": [], "/merchant/orders": [],
      "/merchant/products?q=sony": [products[2]] });
    render(<Merchant />);
    fireEvent.click(screen.getByRole("button", { name: "Inventory & orders" }));
    expect(await screen.findByText("29 products")).toBeInTheDocument();
    const inventory = screen.getAllByRole("table").at(-1)!;
    expect(within(inventory).getAllByRole("row")).toHaveLength(25);
    expect(within(inventory).getByRole("img", { name: "Demo product 1" })).toHaveAttribute("loading", "lazy");
    fireEvent.click(screen.getByRole("button", { name: "Next" }));
    expect(screen.getByText("Showing 25–29 of 29")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Groceries (1)" }));
    expect(screen.getByText("Showing 1–1 of 1")).toBeInTheDocument();
    expect(within(inventory).getByText("Demo product 26")).toBeInTheDocument();
    expect(screen.getByText("29 products")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "All categories (29)" }));
    fireEvent.change(screen.getByLabelText("Search catalogue"), { target: { value: "sony" } });
    fireEvent.click(screen.getByRole("button", { name: "Search" }));
    expect(await screen.findByText("Showing 1–1 of 1")).toBeInTheDocument();
    expect(within(inventory).getByText("Sony WH-CH720N")).toBeInTheDocument();
    expect(calls).toContain("/merchant/products?q=sony");
  });
});
