# AgentPay Nexus — user acceptance testing (UAT) checklist

**Who:** every group member, on their own PC.
**Time:** about 15–20 minutes.
**Goal:** confirm that a real user can install, use and understand the app, and record the result as evidence for the [test report](TEST_REPORT.md).

## Before you start

1. Get the latest version. In PowerShell:

   ```powershell
   cd $HOME\Agent-Pay-Nexus
   git pull
   ```

2. Double-click `Sanduni\start-agentpay.bat` and open the address it prints.
3. Press **Ctrl + Shift + R** once, so the browser loads the newest page.
4. Open **Audit Console**, enter your admin token (from `Sanduni\.env`, the value after `ADMIN_TOKEN=`), then go to **Demo controls → Reset demo data**.

For each step, write **P** (pass) or **F** (fail). For any F, write what you saw in the Notes column, and add a screenshot if you can. **Never put your admin token or `.env` contents in a screenshot or in your notes.**

## Checklist

### A. Setup

| ID | Step | Expected | P/F | Notes |
|---|---|---|---|---|
| U-01 | Run `start-agentpay.bat` | It ends with "AgentPay is running" and an address | | |
| U-02 | Open the address | The AgentPay page loads, with the shield logo and five tabs | | |
| U-03 | Click the sun/moon button, then reload the page | The theme changes and stays after the reload | | |

### B. Shopping and payment

| ID | Step | Expected | P/F | Notes |
|---|---|---|---|---|
| U-04 | Shopper: type `wireless noise cancelling headphones`, budget `150`, then click **Find matching products** | "I understood: …" appears, with the Sony WH-CH720N at $128.00 | | |
| U-05 | Click **Select** on the Sony | Checkout summary shows a $128.00 total, within budget | | |
| U-06 | Click **Review & pay in Secure Wallet** | The Wallet shows the item, $128.00, the payee, "Within budget" and 3/3 security checks | | |
| U-07 | Click **Approve exact terms** | "Order confirmed" and all five progress steps are green | | |
| U-08 | Merchant → **Inventory & orders** | The order is listed as Completed | | |
| U-09 | Mock Bank → **Account & receipts** | Balance $372.00, with a receipt for $128.00 | | |
| U-10 | Audit Console → **Transaction trace** | The latest trace has 10 events | | |

### C. Rejecting and other requests

| ID | Step | Expected | P/F | Notes |
|---|---|---|---|---|
| U-11 | Shopper: type `headphones`, budget `150`, select the JBL Tune 770NC, open the Wallet and click **Reject purchase** | Nothing is paid; the Merchant shows the checkout as Rejected | | |
| U-12 | Shopper: `2 headphones under $300`, budget `300` | Offers show the price × 2 | | |
| U-13 | Shopper: `something nice`, budget `50` | A helpful "no match" reply; no error | | |

### D. Failure scenarios (Audit Console → Demo controls)

Load the scenario, buy the Sony ($128) with a budget of 150, and approve it. Click **Reset demo data** after each one.

| ID | Scenario | Expected | P/F | Notes |
|---|---|---|---|---|
| U-14 | B: Insufficient funds | Declined: insufficient funds; no order; balance unchanged | | |
| U-15 | C: Over per-payment limit | Declined: per-payment limit | | |
| U-16 | G: Over daily limit | Declined: daily limit | | |
| U-17 | D: Out of stock | Sony shows "Not enough stock" and can't be selected | | |
| U-18 | Click **Reset demo data** | Balance back to $500, Sony stock 12 | | |

### E. Security and usability

| ID | Step | Expected | P/F | Notes |
|---|---|---|---|---|
| U-19 | Audit Console: enter a wrong token | Access refused; no audit data shown | | |
| U-20 | Turn **Inspector On**, look at any tab, then turn it Off | Extra explanations appear and disappear | | |
| U-21 | Make the browser window narrow, like a phone | Everything still fits; nothing is cut off | | |
| U-22 | Double-click `stop-agentpay.bat`, then `start-agentpay.bat` again | The app restarts and your data is still there | | |

### F. Overall opinion (1 = poor, 5 = excellent)

| Question | Score 1–5 | Comment |
|---|---|---|
| How easy was it to install and start? | | |
| How clear was the purchase flow? | | |
| How clear were the error and decline messages? | | |
| How does the app look? | | |

## Sending your results

Send Hirun a copy of your filled-in table, together with:
- your name and the date;
- your Windows version and browser (for example, Windows 11, Chrome);
- any screenshots for failed steps (no tokens on screen).

The results will be summarized in section 10 of the [test report](TEST_REPORT.md).

## Results summary (filled in by Hirun)

| Member | Date | Passed | Failed | Notes |
|---|---|---|---|---|
| Jayalath J.H.P.H.K. | | /22 | | |
| Dahamsa WKMS | | /22 | | |
| Seneviratne MVTP | | /22 | | |
| Kamburawala K.K.D.S.V. | | /22 | | |
| Udeshika P S | | /22 | | |
