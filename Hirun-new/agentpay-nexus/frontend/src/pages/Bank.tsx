import { useMemo } from "react";
import { BookLock, CircleCheck, Gauge, Hourglass, Landmark, ReceiptText, Repeat, ShieldCheck, Wallet } from "lucide-react";
import { Account, Checkout, LedgerEntry, Mandate, money, Payment, relative, shortId, time, useApi } from "../api";
import { Alert, Badge, Card, Checks, CheckState, Empty, KV, PageHeader, Stat, StatusBadge, Tech } from "../ui";

function useBankData() {
  const accounts = useApi<Account[]>("/bank/accounts", { interval: 3000 });
  const payments = useApi<Payment[]>("/bank/transactions", { interval: 3000 });
  const ledger = useApi<LedgerEntry[]>("/bank/ledger", { interval: 3000 });
  const checkouts = useApi<Checkout[]>("/merchant/checkouts", { interval: 5000 });
  const byCheckout = useMemo(() => new Map((checkouts.data ?? []).map((c) => [c.id, c])), [checkouts.data]);
  const account = accounts.data?.find((a) => a.id === "account-demo") ?? accounts.data?.[0];
  return { account, payments: payments.data ?? [], ledger: ledger.data ?? [], byCheckout, error: accounts.error || payments.error };
}

const REASON: Record<string, string> = {
  insufficient_funds: "Insufficient funds", payment_limit_exceeded: "Over per-payment limit", daily_limit_exceeded: "Over daily limit", account_inactive: "Account inactive",
};

export function BankAccount() {
  const { account, payments, ledger, byCheckout, error } = useBankData();
  const today = new Date().toDateString();
  const spentToday = ledger.filter((l) => new Date(l.created_at).toDateString() === today).reduce((s, l) => s + l.amount, 0);
  const receipt = payments.find((p) => p.outcome === "approved");
  const receiptCheckout = receipt ? byCheckout.get(receipt.checkout_id) : undefined;
  const dailyPct = account ? (spentToday / account.daily_limit) * 100 : 0;

  return (
    <>
      <PageHeader eyebrow="Mock Bank & Payment · Kamburawala" title="Account & receipts" description="Simulated account balance, spending limits and receipts. No real money or card network is involved."
        actions={<Badge tone="info" dot>Simulated sandbox</Badge>} />
      {error && <Alert tone="error">{error}</Alert>}
      <div className="grid cols-3" style={{ marginBottom: 20 }}>
        <Stat label="Available balance" icon={<Wallet size={16} />} value={account ? money(account.balance) : "—"} unit={account?.currency} hint={account ? `Account ${account.masked_number}` : undefined} />
        <Stat label="Daily spending" icon={<Gauge size={16} />} value={money(spentToday)} unit={account ? `of ${money(account.daily_limit)}` : undefined}
          meter={{ value: dailyPct, tone: dailyPct > 90 ? "bad" : dailyPct > 70 ? "warn" : undefined }} hint={account ? `${money(Math.max(0, account.daily_limit - spentToday))} left today · per payment max ${money(account.limit)}` : undefined} />
        <Stat label="Account status" icon={<ShieldCheck size={16} />} value={<span className={account?.status === "active" ? "ok-text" : "bad-text"}>{account ? account.status[0].toUpperCase() + account.status.slice(1) : "—"}</span>} hint="Overdraft disabled for demo accounts" />
      </div>
      <div className="split-wide">
        <Card title={receipt ? `Receipt ${receipt.receipt_reference}` : "Latest receipt"} icon={<ReceiptText size={16} />} actions={receipt && <StatusBadge status="approved" />}>
          {!receipt ? <Empty icon={<ReceiptText />} title="No approved payments yet" /> : (
            <div className="stack">
              <div className="row between"><span className="muted">Amount</span><span style={{ fontSize: 26, fontWeight: 650 }} className="ok-text">{money(receipt.amount)} <small className="subtle" style={{ fontSize: 13 }}>{receipt.currency}</small></span></div>
              <KV rows={[
                ["Merchant", <span className="row" style={{ gap: 6, justifyContent: "flex-end" }}>{receiptCheckout?.merchant_id ?? "—"} <Badge tone="ok">Verified</Badge></span>],
                ["Item", receiptCheckout ? `${receiptCheckout.items[0]?.name} (qty ${receiptCheckout.items[0]?.quantity})` : "—"],
                ["Paid from", account ? `Demo account ${account.masked_number}` : "—"],
                ["Reference", <span className="mono">{receipt.receipt_reference}</span>],
                ["Transaction", <span className="mono">{shortId(receipt.id)}</span>],
              ]} />
              <Alert tone="success">Result returned to the Wallet, which forwarded it to the merchant.</Alert>
            </div>
          )}
        </Card>
        <Card title="Recent payment decisions" icon={<Landmark size={16} />} subtitle="Every decision is deterministic and recorded once">
          {!payments.length ? <Empty title="No payment decisions yet" /> : (
            <div className="stack" style={{ gap: 10 }}>
              {payments.slice(0, 6).map((p) => {
                const c = byCheckout.get(p.checkout_id);
                const ok = p.outcome === "approved";
                return (
                  <div key={p.id} className="card card-pad" style={{ background: "var(--surface-2)", borderLeft: `3px solid var(--${ok ? "ok" : "bad"})` }}>
                    <div className="row between"><strong>{c?.merchant_id ?? "Merchant"} · {money(p.amount)}</strong><StatusBadge status={p.outcome} label={ok ? "Approved" : `Declined · ${REASON[p.reason ?? ""] ?? p.reason}`} /></div>
                    <div className="row between" style={{ marginTop: 6 }}><span className="cell-sub">{c?.items[0]?.name ?? "—"}</span><span className="cell-sub">{ok ? `Ledger debit · ${p.receipt_reference}` : "No debit"}</span></div>
                  </div>
                );
              })}
            </div>
          )}
        </Card>
      </div>
    </>
  );
}

function decisionChecks(p: Payment, account?: Account): { name: string; state: CheckState; detail?: string }[] {
  const fail = (reason: string): CheckState => (p.reason === reason ? "fail" : "pass");
  return [
    { name: "Mandate signature, binding & expiry", state: "pass", detail: "verified first" },
    { name: "Mandate not used before", state: "pass", detail: "single use" },
    { name: "Account active", state: fail("account_inactive") },
    { name: "Within per-payment limit", state: fail("payment_limit_exceeded"), detail: account ? `≤ ${money(account.limit)}` : undefined },
    { name: "Within daily limit", state: fail("daily_limit_exceeded"), detail: account ? `≤ ${money(account.daily_limit)}` : undefined },
    { name: "Sufficient balance", state: fail("insufficient_funds") },
  ];
}

export function Ledger() {
  const { account, payments, ledger, byCheckout } = useBankData();
  const queue = useApi<Mandate[]>("/bank/pending-mandates", { interval: 3000 });
  const latest = payments[0];

  return (
    <>
      <PageHeader eyebrow="Mock Bank & Payment · Kamburawala" title="Authorization & ledger" description="How the bank decided each payment, and the append-only ledger of debits. Retries with the same idempotency key never debit twice." />
      <div className="split-wide" style={{ marginBottom: 20 }}>
        <Card title="Latest authorization" icon={<ShieldCheck size={16} />} subtitle={latest ? `${money(latest.amount)} · ${byCheckout.get(latest.checkout_id)?.merchant_id ?? ""}` : undefined}
          actions={latest && <StatusBadge status={latest.outcome} />}>
          {!latest ? <Empty title="No authorization yet" /> : <Checks items={decisionChecks(latest, account)} />}
          <p className="subtle" style={{ fontSize: 12.5, marginTop: 12 }}>Invalid or expired evidence is rejected before this point and never creates a transaction.</p>
        </Card>
        <div className="stack">
          <Card title="Replay protection" icon={<Repeat size={16} />}>
            <p className="muted">Each payment request carries an idempotency key. The same key with the same request returns the original result; the same key with a different request is rejected. Neither creates a second debit.</p>
            <div className="grid cols-2" style={{ marginTop: 14 }}>
              <div className="card stat"><div className="label">Decisions</div><div className="value" style={{ fontSize: 22 }}>{payments.length}</div></div>
              <div className="card stat"><div className="label">Ledger debits</div><div className="value" style={{ fontSize: 22 }}>{ledger.length}</div></div>
            </div>
          </Card>
          <Card title="Awaiting Wallet submission" icon={<Hourglass size={16} />}>
            {!queue.data?.length ? <Empty icon={<CircleCheck />} title="Queue is empty" /> : (
              <KV rows={queue.data.map((m) => [<span className="mono">{shortId(m.id)}</span>, <span>{byCheckout.get(m.checkout_id) ? money(byCheckout.get(m.checkout_id)!.total) : "—"} · <StatusBadge status={m.status} /></span>])} />
            )}
          </Card>
        </div>
      </div>
      <div className="stack">
        <Card title="Payment decisions" icon={<Landmark size={16} />} bodyClass="table-wrap">
          {!payments.length ? <Empty title="No decisions yet" /> : (
            <table>
              <thead><tr><th>Transaction</th><th>Idempotency key</th><th>Payee</th><th className="num">Amount</th><th>Outcome</th><th>Receipt</th></tr></thead>
              <tbody>
                {payments.map((p) => (
                  <tr key={p.id}>
                    <td className="mono">{shortId(p.id)}</td>
                    <td className="mono subtle">{p.idempotency_key.length > 22 ? `${p.idempotency_key.slice(0, 22)}…` : p.idempotency_key}</td>
                    <td>{byCheckout.get(p.checkout_id)?.merchant_id ?? "—"}</td>
                    <td className="num">{money(p.amount)}</td>
                    <td><StatusBadge status={p.outcome} label={p.outcome === "approved" ? "Approved" : `Declined · ${REASON[p.reason ?? ""] ?? p.reason}`} /></td>
                    <td className="mono subtle">{p.receipt_reference ?? "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </Card>
        <Card title="Ledger" icon={<BookLock size={16} />} subtitle="One debit per approved payment" bodyClass="table-wrap">
          {!ledger.length ? <Empty title="No ledger entries yet" /> : (
            <table>
              <thead><tr><th>Entry</th><th>Time</th><th>Transaction</th><th className="num">Debit</th><th className="num">Balance after</th></tr></thead>
              <tbody>
                {ledger.map((l) => (
                  <tr key={l.id}>
                    <td className="mono">{shortId(l.id)}</td>
                    <td className="subtle">{time(l.created_at)} · {relative(l.created_at)}</td>
                    <td className="mono">{shortId(l.transaction_id)}</td>
                    <td className="num accent-text">−{money(l.amount)}</td>
                    <td className="num">{money(l.balance_after)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
          <Tech><p className="subtle mono" style={{ padding: "0 16px 14px" }}>account {account?.id}</p></Tech>
        </Card>
      </div>
    </>
  );
}
