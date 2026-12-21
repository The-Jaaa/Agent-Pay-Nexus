import { test, expect, button, expectNoPaymentOrOrder, openSonyCheckout } from "./helpers";

test("Wallet rejection closes the checkout without an order or bank debit", async ({ page, api }) => {
  await openSonyCheckout(page);
  await button(page, "Reject purchase").click();
  await expect(page.getByRole("status").filter({ hasText: "Checkout rejected. No payment was submitted." })).toBeVisible();
  await expectNoPaymentOrOrder(api);
  await button(page, "Merchant").click();
  await expect(page.getByText("No checkout is holding a price right now.", { exact: true })).toBeVisible();
  await button(page, "Inventory & orders").click();
  await expect(page.getByRole("list", { name: "Checkouts" }).getByText("Rejected", { exact: true })).toBeVisible();
  await expect(page.getByText("No order has been completed yet.", { exact: true })).toBeVisible();
});
