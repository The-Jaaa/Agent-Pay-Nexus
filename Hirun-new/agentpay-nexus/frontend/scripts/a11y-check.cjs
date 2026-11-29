/* Accessibility check of the Shopping Agent screens (NFR-08).
 *
 * 1. axe-core (WCAG 2.0/2.1/2.2 A and AA, plus best practices) on the Assistant (empty, results with a follow-up,
 *    a suggestion with an unclear request) and Activity, in the dark and light themes.
 * 2. A keyboard-only purchase: choose Shopper, search, "Cheaper", pick an offer, Review & pay, Approve, Pay, Activity.
 *    Every focused element must show a visible focus indicator.
 *
 * Needs the API (port 8000) and the web app (port 5173) running, and Playwright with Chromium installed.
 * Run from frontend/:  node scripts/a11y-check.cjs     Exit code 1 if anything fails.
 */
const { chromium } = require("playwright");
const fs = require("fs");

const APP = process.env.APP_URL || "http://localhost:5173";
const AXE = fs.readFileSync(require.resolve("axe-core/axe.min.js"), "utf8");
const TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa", "best-practice"];

async function open(browser, setup) {
  const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
  await page.goto(APP);
  await page.evaluate(setup);
  await page.reload();
  await page.waitForTimeout(800);
  return page;
}

async function axeAudit(browser) {
  let failures = 0;
  for (const theme of ["dark", "light"]) {
    const page = await open(browser, `localStorage.clear(); localStorage.setItem("agentpay.theme", "${theme}");
      localStorage.setItem("agentpay.identity", "shopper"); localStorage.setItem("agentpay.page", "assistant");`);
    const send = async (text) => { await page.fill("#request", text); await page.keyboard.press("Enter"); await page.waitForTimeout(1200); };
    const audit = async (name) => {
      await page.addScriptTag({ content: AXE });
      const result = await page.evaluate(async (tags) => await axe.run(document, { runOnly: { type: "tag", values: tags } }), TAGS);
      console.log(`axe · ${theme} · ${name}: ${result.violations.length} rule(s) failing, ${result.passes.length} passing`);
      for (const v of result.violations) console.log(`  - [${v.impact}] ${v.id} (${v.nodes.length}): ${v.help} e.g. ${v.nodes[0].target.join(" ")}`);
      failures += result.violations.length;
    };
    await audit("Assistant, empty");
    await send("wireless noise cancelling headphones");
    await send("cheaper");
    await audit("Assistant, results and a follow-up");
    await page.fill('input[aria-label="Budget in USD"]', "50");
    await send("headphones");
    await send("please find the best one");
    await audit("Assistant, suggestion and unclear request");
    await page.click('nav button:has-text("Activity")');
    await page.waitForTimeout(1500);
    await audit("Activity");
    await page.close();
  }
  return failures;
}

async function keyboardRun(browser) {
  const page = await open(browser, `localStorage.clear(); localStorage.setItem("agentpay.theme", "light");`);
  let failures = 0;
  const focused = () => page.evaluate(() => {
    const el = document.activeElement;
    const style = getComputedStyle(el);
    const box = el.closest(".composer");
    const visible = (style.outlineStyle !== "none" && parseFloat(style.outlineWidth) > 0) || style.boxShadow !== "none"
      || (box && getComputedStyle(box).boxShadow !== "none");
    return { text: (el.getAttribute("aria-label") || el.innerText || el.placeholder || el.tagName).trim().replace(/\s+/g, " "), tag: el.tagName, visible };
  });
  const tabTo = async (label, match) => {
    for (let i = 1; i <= 60; i++) {
      await page.keyboard.press("Tab");
      const f = await focused();
      if (match(f)) {
        console.log(`keyboard · ${label.padEnd(30)} ${i} Tab(s), focus visible: ${f.visible}`);
        if (!f.visible) failures += 1;
        return;
      }
    }
    console.log(`keyboard · ${label}: NOT REACHED`);
    failures += 1;
  };
  const check = async (label, ok) => { console.log(`keyboard · ${label.padEnd(30)} ${ok ? "ok" : "FAILED"}`); if (!ok) failures += 1; };
  await tabTo("Identity: Shopper", (f) => f.text.startsWith("Shopper"));
  await page.keyboard.press("Enter");
  await page.waitForTimeout(800);
  await tabTo("Skip to main content", (f) => f.text === "Skip to main content");
  await page.keyboard.press("Enter");
  await tabTo("Message box", (f) => f.tag === "TEXTAREA");
  await page.keyboard.type("wireless noise cancelling headphones");
  await page.keyboard.press("Enter");
  await page.waitForTimeout(1500);
  await check("Agent replied", (await page.locator("text=I understood").count()) > 0);
  await tabTo('Chip "Cheaper"', (f) => f.text === "Cheaper");
  await page.keyboard.press("Enter");
  await page.waitForTimeout(1500);
  await check("Search refined", (await page.locator("text=Refined:").count()) > 0);
  await tabTo("Offer", (f) => f.tag === "BUTTON" && f.text.includes("in stock"));
  await page.keyboard.press("Space");
  await tabTo("Review & pay in Secure Wallet", (f) => f.text.startsWith("Review & pay"));
  await page.keyboard.press("Enter");
  await page.waitForTimeout(2500);
  await tabTo("Wallet: Approve", (f) => f.text.startsWith("Approve exact terms"));
  await page.keyboard.press("Enter");
  await page.waitForTimeout(2500);
  await tabTo("Wallet: Pay", (f) => f.text.includes("with Mock Bank"));
  await page.keyboard.press("Enter");
  await page.waitForTimeout(3000);
  await check("Order completed", (await page.locator(".toasts").innerText()).includes("order completed"));
  await tabTo("Sidebar: Activity", (f) => f.text === "Activity");
  await page.keyboard.press("Enter");
  await page.waitForTimeout(1500);
  await check("Activity timeline shown", (await page.locator(".steps .step").count()) > 0);
  await page.close();
  return failures;
}

(async () => {
  const browser = await chromium.launch();
  const failures = (await axeAudit(browser)) + (await keyboardRun(browser));
  await browser.close();
  console.log(failures === 0 ? "PASS: no accessibility violations, and the keyboard-only purchase works with visible focus" : `FAIL: ${failures} problem(s)`);
  process.exit(failures === 0 ? 0 : 1);
})();
