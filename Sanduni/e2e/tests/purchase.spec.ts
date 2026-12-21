import { test, expect, approveSony, button, json, openAudit } from "./helpers";

test("Sony purchase completes and is visible in Merchant, Bank and Audit", async ({ page, api }) => {
  const session = await approveSony(page);
  await button(page, "Merchant").click();
  await button(page, "Inventory & orders").click();
  const orders = page.getByRole("region", { name: "Recent orders" });
  await expect(orders.getByRole("cell", { name: "Completed", exact: true })).toHaveCount(1);

  await button(page, "Mock Bank").click();
  await expect(page.getByText("$372.00 USD", { exact: true })).toBeVisible();
  await button(page, "Authorization & ledger").click();
  const ledger = page.getByRole("region", { name: "Ledger" });
  await expect(ledger.getByRole("row")).toHaveCount(2);
  await expect(ledger.getByRole("row").nth(1)).toContainText("$128.00");
  expect(await json<unknown[]>(await api.get("/api/bank/ledger"))).toHaveLength(1);
  expect(await json<unknown[]>(await api.get("/api/merchant/orders"))).toHaveLength(1);

  await openAudit(page);
  await button(page, "Transaction trace").click();
  await page.getByLabel("Search by trace, transaction or session ID").fill(session.trace_id);
  const trace = page.getByRole("list", { name: "Traces" }).getByRole("button");
  await expect(trace).toHaveCount(1);
  await expect(trace).toContainText("10 events");
  await trace.click();
  await expect(page.getByRole("list", { name: "Event timeline" }).getByRole("listitem")).toHaveCount(10);
});
