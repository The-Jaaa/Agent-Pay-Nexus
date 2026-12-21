import { test, expect, button, expectNoPaymentOrOrder, json, loadScenario, openAudit, openSonyCheckout, sony, submitRequest } from "./helpers";

type Account = { balance: string; limit: string; daily_limit: string };
type Product = { id: string; stock: number };
type Decision = { outcome: string; reason: string };

const declinedScenarios = [
  { code: "B", field: "balance", amount: "40.00", reason: "insufficient_funds", label: "Insufficient funds" },
  { code: "C", field: "limit", amount: "50.00", reason: "payment_limit_exceeded", label: "Over per-payment limit" },
  { code: "G", field: "daily_limit", amount: "100.00", reason: "daily_limit_exceeded", label: "Over daily limit" },
] as const;

for (const scenario of declinedScenarios) {
  test(`scenario ${scenario.code} declines with ${scenario.reason}`, async ({ page, api }) => {
    await loadScenario(api, scenario.code);
    const [account] = await json<Account[]>(await api.get("/api/bank/accounts"));
    expect(account[scenario.field]).toBe(scenario.amount);
    await openSonyCheckout(page);
    await button(page, "Approve exact terms").click();
    await expect(page.getByRole("status").filter({ hasText: "Order rejected:" })).toContainText(scenario.reason.replaceAll("_", " "));
    await button(page, "Mock Bank").click();
    await button(page, "Authorization & ledger").click();
    await expect(page.getByRole("region", { name: "Payment decisions" }).getByText(`Declined · ${scenario.label}`)).toBeVisible();
    const decisions = await json<Decision[]>(await api.get("/api/bank/transactions"));
    expect(decisions).toHaveLength(1);
    expect(decisions[0]).toMatchObject({ outcome: "declined", reason: scenario.reason });
    await expectNoPaymentOrOrder(api);
  });
}

test("scenario D prevents selecting out-of-stock Sony headphones", async ({ page, api }) => {
  await loadScenario(api, "D");
  await page.goto("/");
  await submitRequest(page);
  const select = button(page, `Select ${sony}`);
  await expect(select).toBeDisabled();
  const offers = page.getByRole("list", { name: "Offers for Find headphones under $150" });
  await expect(offers.getByRole("listitem").filter({ has: select }).getByText("Not enough stock")).toBeVisible();
});

test("Reset demo data restores scenario A balance and Sony stock", async ({ page, api }) => {
  await loadScenario(api, "B");
  await page.goto("/");
  await openAudit(page);
  await button(page, "Demo controls").click();
  await expect(page.getByText("$40.00", { exact: true })).toBeVisible();
  await button(page, "Reset demo data").click();
  await expect(page.getByText("$500.00", { exact: true })).toBeVisible();
  await expect(page.getByText("12 units", { exact: true })).toBeVisible();
  const scenario = page.getByRole("list", { name: "Scenario presets" }).getByRole("listitem").filter({ hasText: "Normal purchase" });
  await expect(scenario.getByText("Active", { exact: true })).toBeVisible();
  const [account] = await json<Account[]>(await api.get("/api/bank/accounts"));
  expect(account).toMatchObject({ balance: "500.00", limit: "250.00", daily_limit: "500.00" });
  const products = await json<Product[]>(await api.get("/api/merchant/products"));
  expect(products.find(row => row.id === "product-sony")?.stock).toBe(12);
});
