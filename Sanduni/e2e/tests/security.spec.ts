import type { APIRequestContext } from "@playwright/test";
import { walletToken } from "../settings.mjs";
import { test, expect, button, json } from "./helpers";

const wallet = { "X-AgentPay-Caller": "secure-wallet", "X-Service-Token": walletToken };

// Exercise the HTTP payment authorization interface with a genuine signed
// demo mandate, created through the existing public checkout flow.
async function approvedMandate(api: APIRequestContext, product: string, query: string) {
  const session = await json<{ id: string }>(await api.post("/api/shopping/sessions", {
    data: { query, budget: "150.00" },
  }), 201);
  const cart = await json<{ id: string }>(await api.post("/api/merchant/carts", {
    data: { session_id: session.id, product_id: product, quantity: 1 },
  }), 201);
  const checkout = await json<{ id: string }>(await api.post(`/api/merchant/checkouts/${cart.id}`), 201);
  const approval = await json<{ mandates: { id: string; type: string }[] }>(
    await api.post(`/api/wallet/reviews/${checkout.id}/approve`, { data: { credential_id: "credential-demo" } })
  );
  const mandate = approval.mandates.find(row => row.type === "PaymentMandate");
  expect(mandate).toBeDefined();
  return mandate!.id;
}

test("Audit Console rejects an incorrect token and shows no audit data", async ({ page }) => {
  await page.goto("/");
  await button(page, "Audit Console").click();
  await page.getByLabel("Demo administrator token").fill("e2e-wrong-token");
  await button(page, "Open audit console").click();
  await expect(page.getByRole("alert")).toContainText("Authorized demo administrator required");
  await expect(page.getByRole("navigation", { name: "Audit Console views" })).toHaveCount(0);
  await expect(page.getByRole("list", { name: "Traces" })).toHaveCount(0);
  await expect(page.getByLabel("Demo administrator token")).toBeVisible();
});

test("same payment idempotency key and request replay the original result", async ({ api }) => {
  const mandate = await approvedMandate(api, "product-sony", "headphones");
  const request = { payment_mandate_id: mandate, account_id: "account-demo", idempotency_key: "e2e-same-request" };
  const first = await json<{ id: string; outcome: string; replayed: boolean }>(
    await api.post("/api/bank/authorize", { headers: wallet, data: request })
  );
  expect(first).toMatchObject({ outcome: "approved", replayed: false });
  const replay = await json<typeof first>(await api.post("/api/bank/authorize", { headers: wallet, data: request }));
  expect(replay).toEqual({ ...first, replayed: true });
  expect(await json<unknown[]>(await api.get("/api/bank/ledger"))).toHaveLength(1);
  const [account] = await json<{ balance: string }[]>(await api.get("/api/bank/accounts"));
  expect(account.balance).toBe("372.00");
});

test("same payment idempotency key with a different request returns 409", async ({ api }) => {
  const firstMandate = await approvedMandate(api, "product-jbl", "headphones");
  const request = { payment_mandate_id: firstMandate, account_id: "account-demo", idempotency_key: "e2e-conflicting-request" };
  const first = await json<{ outcome: string }>(await api.post("/api/bank/authorize", { headers: wallet, data: request }));
  expect(first.outcome).toBe("approved");
  const another = await approvedMandate(api, "product-keyboard", "keyboard");
  const conflict = await api.post("/api/bank/authorize", {
    headers: wallet,
    data: { ...request, payment_mandate_id: another },
  });
  expect(conflict.status()).toBe(409);
  expect(await json<unknown[]>(await api.get("/api/bank/ledger"))).toHaveLength(1);
});
