import { test, expect, button, json, sony, submitRequest } from "./helpers";

test("headphone request is understood by rules and includes the Sony offer", async ({ page }) => {
  await page.goto("/");
  await submitRequest(page);
  await expect(page.getByText(/I understood:.*headphones.*quantity 1/)).toBeVisible();
  await expect(page.getByRole("list", { name: "Offers for Find headphones under $150" }).getByText(sony, { exact: true })).toBeVisible();
  await expect(button(page, `Select ${sony}`)).toBeEnabled();
  await expect(page.getByText("Read by rules", { exact: true })).toBeVisible();
});

test("quantity two shows the unit price and doubled total", async ({ page }) => {
  await page.goto("/");
  await submitRequest(page, "2 headphones under $300", "300");
  await expect(page.getByText(/I understood:.*quantity 2/)).toBeVisible();
  const offers = page.getByRole("list", { name: "Offers for 2 headphones under $300" });
  await expect(offers.getByRole("listitem").filter({ has: button(page, `Select ${sony}`) }).getByText("$128.00 × 2 = $256.00", { exact: true })).toBeVisible();
});

test("a request with no matches suggests how to try again", async ({ page }) => {
  await page.goto("/");
  await submitRequest(page, "something nice");
  const reply = page.getByRole("status").filter({ hasText: "No product in the Merchant catalogue matches" });
  await expect(reply).toContainText("Try different words or a higher budget.");
  await expect(page.getByRole("list", { name: /Offers for/ })).toHaveCount(0);
});

test("more than twelve grocery offers can be expanded", async ({ page }) => {
  await page.goto("/");
  await submitRequest(page, "groceries under $50", "50");
  const list = page.getByRole("list", { name: "Offers for groceries under $50" });
  const expand = page.getByRole("button", { name: /Show all \d+ offers/ });
  await expect(expand).toBeVisible();
  const count = Number((await expand.innerText()).match(/\d+/)?.[0]);
  expect(count).toBeGreaterThan(12);
  await expect(list.getByRole("listitem")).toHaveCount(12);
  await expand.click();
  await expect(list.getByRole("listitem")).toHaveCount(count);
  await expect(button(page, "Show first 12 offers")).toBeVisible();
});

test("example chips fill the form without submitting a request", async ({ page, api }) => {
  await page.goto("/");
  await button(page, "laptop under $1500").click();
  await expect(page.getByLabel("Purchase request")).toHaveValue("laptop under $1500");
  await expect(page.getByLabel("Budget (USD)")).toHaveValue("1500");
  await button(page, "2 headphones under $300").click();
  await expect(page.getByLabel("Purchase request")).toHaveValue("2 headphones under $300");
  await expect(page.getByLabel("Budget (USD)")).toHaveValue("300");
  await expect(page.getByRole("list", { name: "Conversation" })).toHaveCount(0);
  expect(await json<unknown[]>(await api.get("/api/shopping/sessions"))).toEqual([]);
});
