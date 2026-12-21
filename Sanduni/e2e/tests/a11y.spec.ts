import { AxeBuilder } from "@axe-core/playwright";
import { test, expect, button, openView, openWorkspace, prepareViews, workspaces } from "./helpers";

for (const theme of ["dark", "light"] as const) {
  for (const width of [1440, 375]) {
    test(`axe on all 11 views, ${theme} theme, ${width}px`, async ({ page, api }) => {
      test.setTimeout(90_000);
      await page.setViewportSize({ width, height: 900 });
      await prepareViews(page, api);
      if (theme === "light") await button(page, "Switch to light theme").click();
      await expect(page.locator("html")).toHaveAttribute("data-theme", theme);
      let scans = 0;
      for (const [workspace, views] of workspaces) {
        await openWorkspace(page, workspace);
        for (const view of views) {
          await test.step(`${workspace} / ${view}`, async () => {
            await openView(page, view);
            const result = await new AxeBuilder({ page }).analyze();
            const serious = result.violations
              .filter(violation => violation.impact === "serious" || violation.impact === "critical")
              .map(violation => ({ id: violation.id, impact: violation.impact, targets: violation.nodes.map(node => node.target) }));
            expect(serious, `${workspace} / ${view} must have no serious or critical accessibility findings`).toEqual([]);
            scans++;
          });
        }
      }
      expect(scans).toBe(11);
    });
  }
}
