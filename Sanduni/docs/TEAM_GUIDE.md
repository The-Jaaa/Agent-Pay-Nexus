# AgentPay Nexus team guide

This guide explains how to get AgentPay Nexus running on your own Windows PC and how to use each part of the app. You do not need Python, and you do not need to copy any passwords.

## 1. First-time setup (about 10 minutes)

1. Install **Git**: https://git-scm.com/download/win (accept the defaults).
2. Install **Docker Desktop**: https://www.docker.com/products/docker-desktop/ (restart the PC if it asks).
3. Open Docker Desktop once and wait until it shows **Engine running**.
4. Open **PowerShell** and download the project into your user folder:

   ```powershell
   cd $HOME
   git clone https://github.com/The-Jaaa/Agent-Pay-Nexus.git
   ```

   Always run `cd $HOME` first. Cloning inside `C:\Windows\System32` fails with "Permission denied".
5. In File Explorer, open `C:\Users\<your name>\Agent-Pay-Nexus\Sanduni` and double-click **start-agentpay.bat**.
   - The first start takes a few minutes while Docker builds the app. Later starts are quick.
   - It creates your private settings file `Sanduni\.env` automatically.
6. Open the address the window prints, usually http://localhost:8080 (or 8090 to 8099 if 8080 is busy).

## 2. Everyday use

| To | Do this |
|---|---|
| Start | Make sure Docker Desktop is running, then double-click **start-agentpay.bat** |
| Stop (keeps your data) | Double-click **stop-agentpay.bat** |
| Start fresh | Double-click **reset-agentpay.bat** and type `y`. This deletes the demo data on your PC only |
| Get the latest version | In PowerShell: `cd $HOME\Agent-Pay-Nexus`, then `git pull`, then start again |

**Audit Console token:** open `Sanduni\.env` in Notepad and copy the value after `ADMIN_TOKEN=`. Every PC has its own value. Keep the file private. Never share it, send it in chat or commit it.

**Use only one copy of the project on a PC.** Two copies share the same Docker database and cause a password error.

## 3. Tour of the app

The top bar has the five workspaces, the **Inspector** button and the **sun/moon** button.

- **Sun/moon button:** switches between light and dark themes. The browser remembers your choice.
- **Inspector On:** shows the technical explanations and verification details in every workspace.

### Shopper (Shopping Agent)

1. Type a request, for example **Find headphones under $150**, and a budget (150). You can also click one of the example chips.
2. Click **Find matching products**. The agent shows what it understood (product, budget, quantity) and the matching offers.
3. Click **Select** on an offer. The **Checkout summary** shows the total.
4. Click **Review & pay in Secure Wallet**.

More requests to try:

- `laptop under $1500` (product photos)
- `2 headphones under $300` (quantity: price × 2)
- `groceries under $50` (many results, **Show all**)
- `something nice` (no results; the agent explains why)

**Activity** (next to Assistant) shows the progress of each request.

### Secure Wallet

- Shows the exact terms signed by the Merchant: item, amount, payee, budget check and expiry.
- **Approve exact terms** signs the payment. The Bank then pays and the order completes ("Order confirmed").
- **Reject purchase** signs and pays nothing.
- **Mandate vault** lists all signed mandates.

### Merchant

- **Storefront:** the catalogue (187 products in 22 categories). Try the category chips, the search box and the Next/Previous pages.
- **Inventory & orders:** stock levels, checkouts (completed, rejected, expired) and orders.

### Mock Bank

- **Account & receipts:** balance, limits, daily spending and receipts.
- **Authorization & ledger:** the checks the bank ran for the last payment (a failed check is shown in red), replay protection and the ledger.

### Audit Console

Enter the admin token, then click **Open audit console**.

- **Transaction trace:** every step of a purchase under one trace ID (10 events for a normal purchase). Click an event to see its details; secrets are redacted.
- **Health & rejections:** component health and every rejected step.
- **Demo controls:** load test scenarios and **Reset demo data**.

## 4. Test scenarios

Open **Audit Console → Demo controls** and click **Load** on a scenario. Then, in the Shopper, buy the **Sony WH-CH720N ($128)** with a budget of 150 and approve it in the Wallet.

| Scenario | Setup | What you should see |
|---|---|---|
| A | Normal | Order confirmed, one bank debit |
| B | Balance $40 | Declined: insufficient funds |
| C | Per-payment limit $50 | Declined: per-payment limit |
| D | Sony stock 0 | Sony shows "Not enough stock" and cannot be selected |
| E | Duplicate retry | Covered by the automated tests (no second debit) |
| F | Same key, different request | Covered by the automated tests (rejected) |
| G | Daily limit $100 | Declined: daily limit |

After a declined payment, check **Mock Bank → Authorization & ledger** (the failed check is red) and the trace in the **Audit Console**. When you finish, click **Reset demo data** to return to scenario A.

### Running the tests

Before opening a pull request, follow the [Testing instructions in the README](../README.md#testing) to run the backend, frontend and Chromium end-to-end tests. The E2E suite starts separate local servers with fake credentials and a temporary database. Use its port overrides if your Docker demo is running. GitHub Actions runs the same checks and builds the Docker images for pull requests to `main`.

## 5. Problems and fixes

| Message or symptom | Fix |
|---|---|
| Install Docker Desktop | Install it, then double-click start again |
| Open Docker Desktop and wait for 'Engine running' | Open Docker Desktop, wait about a minute, then try again |
| Port ... is used by another program | Nothing to do: AgentPay picks another port and prints the new address |
| This PC has an older AgentPay database with a different password | Make sure you use only one project folder. Then double-click **reset-agentpay.bat** and type `y` |
| The old design still shows after an update | Press **Ctrl + Shift + R** in the browser |
| The page does not load | Use the exact address the start window printed |

## 6. Notes

- Without Gemini and WSO2, the agent shows **Read by rules**. This is normal on members' PCs. The Gemini and WSO2 AI Gateway setup runs on the demo PC only.
- Everything is demo data. No real money or cards are used.
