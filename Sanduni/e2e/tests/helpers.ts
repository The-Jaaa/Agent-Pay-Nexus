import { test as base, expect, type APIRequestContext, type APIResponse, type Page } from "@playwright/test";
import { adminToken, apiOrigin, assertTestServer, webOrigin } from "../settings.mjs";

export { expect, adminToken };
export const adminHeaders = { "X-Admin-Token": adminToken };
export const sony = "Sony WH-CH720N";

export async function json<T>(response: APIResponse, status = 200): Promise<T> {
  expect(response.status(), `${response.url()} returned an unexpected status`).toBe(status);
  return response.json() as Promise<T>;
}

export async function resetDemo(api: APIRequestContext) {
  const result = await json<{ reset: boolean; scenario: string }>(
    await api.post("/api/admin/reset-all", { headers: adminHeaders })
  );
  expect(result).toEqual({ reset: true, scenario: "A-happy-path-ready" });
}

export async function loadScenario(api: APIRequestContext, code: string) {
  expect(await api.post(`/api/admin/scenarios/${code}`, { headers: adminHeaders })).toBeOK();
}

export const test = base.extend<{ api: APIRequestContext; reset: void }>({
  api: async ({ playwright }, use) => {
    assertTestServer("backend");
    assertTestServer("frontend");
    const api = await playwright.request.newContext({ baseURL: apiOrigin });
    try {
      // Verify the fake credential before any mutation, even on a reused local server.
      expect(await api.get("/api/audit/events?limit=1", { headers: adminHeaders })).toBeOK();
      await use(api);
    } finally {
      await api.dispose();
    }
  },
  page: async ({ page }, use) => {
    const externalRequests: string[] = [];
    await page.route("**/*", route => {
      const url = new URL(route.request().url());
      if (url.origin === apiOrigin || url.origin === webOrigin || ["data:", "blob:"].includes(url.protocol)) {
        return route.continue();
      }
      externalRequests.push(url.origin);
      return route.abort();
    });
    await use(page);
    expect(externalRequests, "E2E pages may only access the two local test servers").toEqual([]);
  },
  reset: [async ({ api }, use) => {
    await resetDemo(api);
    await use();
  }, { auto: true }],
});

export const button = (page: Page, name: string) => page.getByRole("button", { name, exact: true });

type Session = { id: string; trace_id: string };
type Checkout = { checkout_id: string };
type Review = { id: string; review_id: string };

export async function submitRequest(page: Page, query = "Find headphones under $150", budget = "150"): Promise<Session> {
  await page.getByLabel("Purchase request").fill(query);
  await page.getByLabel("Budget (USD)").fill(budget);
  const response = page.waitForResponse(r =>
    r.request().method() === "POST" && new URL(r.url()).pathname === "/api/shopping/sessions"
  );
  await button(page, "Find matching products").click();
  const created = await response;
  expect(created.status()).toBe(201);
  await expect(page.getByText("Read by rules", { exact: true })).toBeVisible();
  return created.json();
}

export async function openSonyCheckout(page: Page) {
  await page.goto("/");
  const session = await submitRequest(page);
  await button(page, `Select ${sony}`).click();
  await button(page, "Review & pay in Secure Wallet").click();
  await expect(page.getByRole("heading", { name: "Review & approve purchase" })).toBeVisible();
  await expect(button(page, "Approve exact terms")).toBeEnabled();
  return session;
}

export async function approveSony(page: Page) {
  const session = await openSonyCheckout(page);
  await button(page, "Approve exact terms").click();
  await expect(page.getByRole("status").filter({ hasText: "Order confirmed:" })).toBeVisible();
  return session;
}

export async function openAudit(page: Page) {
  await button(page, "Audit Console").click();
  const gate = page.getByLabel("Demo administrator token");
  if (await gate.isVisible()) {
    await gate.fill(adminToken);
    await button(page, "Open audit console").click();
  }
  await expect(page.getByRole("navigation", { name: "Audit Console views" })).toBeVisible();
}

export async function expectNoPaymentOrOrder(api: APIRequestContext) {
  expect(await json<unknown[]>(await api.get("/api/bank/ledger"))).toEqual([]);
  expect(await json<unknown[]>(await api.get("/api/merchant/orders"))).toEqual([]);
}

export async function apiCheckout(api: APIRequestContext, decision: "approve" | "reject") {
  const session = await json<Session>(await api.post("/api/shopping/sessions", {
    data: { query: "headphones", budget: "150.00" },
  }), 201);
  const headers = { "X-Trace-Id": session.trace_id };
  const checkout = await json<Checkout>(await api.post(`/api/shopping/sessions/${session.id}/select`, {
    headers, data: { product_id: "product-sony", quantity: 1 },
  }));
  const reviews = await json<Review[]>(await api.get("/api/wallet/reviews"));
  const review = reviews.find(row => row.id === checkout.checkout_id);
  expect(review, "A matching Wallet review must exist").toBeDefined();
  return json<{ status: string; order?: { status: string } }>(
    await api.post(`/api/wallet/reviews/${review!.review_id}/${decision}`, {
      headers, data: decision === "reject" ? { reason: "E2E rejection" } : {},
    })
  );
}

export const workspaces = [
  ["Shopper", ["Assistant", "Activity"]],
  ["Secure Wallet", ["Review & approve", "Mandate vault"]],
  ["Merchant", ["Storefront", "Inventory & orders"]],
  ["Mock Bank", ["Account & receipts", "Authorization & ledger"]],
  ["Audit Console", ["Transaction trace", "Health & rejections", "Demo controls"]],
] as const;

export async function openWorkspace(page: Page, workspace: string) {
  if (workspace === "Audit Console") await openAudit(page);
  else await button(page, workspace).click();
}

// Prepare populated views, including the selected-offer button, the rejection
// log and the payment/ledger tables. Use only the real local API and browser UI.
export async function prepareViews(page: Page, api: APIRequestContext) {
  expect((await apiCheckout(api, "reject")).status).toBe("rejected");
  expect((await apiCheckout(api, "approve")).order?.status).toBe("completed");
  await page.goto("/");
  await submitRequest(page);
  await button(page, `Select ${sony}`).click();
  await expect(button(page, `Selected ${sony}`)).toBeDisabled();
}

export async function openView(page: Page, view: string) {
  await button(page, view).click();
  // Wait for real data, not just the navigation button, before inspecting a view.
  switch (view) {
    case "Assistant":
      await expect(button(page, `Selected ${sony}`)).toBeVisible();
      break;
    case "Activity":
      await expect(page.getByRole("region", { name: "Past requests" })).toBeVisible();
      break;
    case "Review & approve":
      await expect(page.getByRole("heading", { name: "Review & approve purchase" })).toBeVisible();
      await expect(page.getByText(/Sony WH-CH720N × 1/)).toBeVisible();
      break;
    case "Mandate vault":
      await expect(page.getByRole("region", { name: "Issued mandates" })).toBeVisible();
      break;
    case "Storefront":
      await expect(page.getByRole("group", { name: "Filter by category" })).toBeVisible();
      break;
    case "Inventory & orders":
      await expect(page.getByRole("region", { name: "Recent orders" })).toBeVisible();
      await expect(page.getByRole("region", { name: "Inventory" })).toBeVisible();
      break;
    case "Account & receipts":
      await expect(page.getByText("$372.00 USD", { exact: true })).toBeVisible();
      break;
    case "Authorization & ledger":
      await expect(page.getByRole("region", { name: "Ledger" })).toBeVisible();
      await expect(page.getByRole("region", { name: "Payment decisions" })).toBeVisible();
      break;
    case "Transaction trace":
      await expect(page.getByRole("list", { name: "Event timeline" })).toBeVisible();
      break;
    case "Health & rejections":
      await expect(page.getByRole("region", { name: "Rejection log" })).toBeVisible();
      break;
    case "Demo controls":
      await expect(page.getByText("11 units", { exact: true })).toBeVisible();
      break;
  }
}
