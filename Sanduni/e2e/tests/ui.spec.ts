import type { Locator, Page } from "@playwright/test";
import { test, expect, button, json, openView, openWorkspace, prepareViews, sony, workspaces } from "./helpers";

test("light and dark theme preference persists after reload", async ({ page }) => {
  await page.goto("/");
  await button(page, "Switch to light theme").click();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
  await page.reload();
  await expect(button(page, "Switch to dark theme")).toBeVisible();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
  await button(page, "Switch to dark theme").click();
  await page.reload();
  await expect(button(page, "Switch to light theme")).toBeVisible();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
});

test("Inspector reveals explanations and hides them again", async ({ page }) => {
  await page.goto("/");
  const explanation = page.getByText(/Describe what you need, for example/);
  await expect(explanation).toHaveCount(0);
  await button(page, "Inspector Off").click();
  await expect(explanation).toBeVisible();
  await expect(page.getByText("Simulated AP2 reference flow")).toBeVisible();
  await button(page, "Inspector On").click();
  await expect(explanation).toHaveCount(0);
  await expect(page.getByText("Simulated AP2 reference flow")).toHaveCount(0);
});

async function tabTo(page: Page, target: Locator) {
  await expect(target).toBeEnabled();
  for (let i = 0; i < 80; i++) {
    if (await target.evaluate(element => element === document.activeElement)) return;
    await page.keyboard.press("Tab");
  }
  throw new Error("The purchase control was not reachable with Tab.");
}

test("a purchase is possible with Tab and Enter alone", async ({ page, api }) => {
  await page.goto("/");
  // The form's default query and budget describe the Sony headphones.
  await expect(page.getByLabel("Budget (USD)")).toHaveValue("150");
  await tabTo(page, button(page, "Find matching products"));
  await page.keyboard.press("Enter");
  const select = button(page, `Select ${sony}`);
  await expect(select).toBeVisible();
  await tabTo(page, select);
  await page.keyboard.press("Enter");
  await expect(button(page, `Selected ${sony}`)).toBeDisabled();
  const review = button(page, "Review & pay in Secure Wallet");
  await tabTo(page, review);
  await page.keyboard.press("Enter");
  const approve = button(page, "Approve exact terms");
  await expect(approve).toBeVisible();
  await tabTo(page, approve);
  await page.keyboard.press("Enter");
  await expect(page.getByRole("status").filter({ hasText: "Order confirmed:" })).toBeVisible();
  expect(await json<unknown[]>(await api.get("/api/bank/ledger"))).toHaveLength(1);
});

test("375 px viewport has no page-wide horizontal overflow across all workspaces", async ({ page, api }) => {
  await page.setViewportSize({ width: 375, height: 900 });
  await prepareViews(page, api);
  for (const [workspace, views] of workspaces) {
    await openWorkspace(page, workspace);
    for (const view of views) {
      await test.step(`${workspace} / ${view}`, async () => {
        await openView(page, view);
        await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(375);
      });
    }
  }
});
