import { useMemo, useState } from "react";
import { ArrowDown, ArrowRight, BadgeCheck, CircleCheck, CircleDashed, CircleX, CreditCard, FileSignature, KeyRound, Landmark, Lock, Package, ReceiptText, ShieldCheck, Sparkles, Store, Wallet as WalletIcon } from "lucide-react";
import { Account, Checkout, Mandate, money, Payment, post, relative, shortId, useApi, WalletPaymentResult } from "../api";
import { handoff, useNav } from "../nav";
import { Alert, Badge, Card, Checks, CheckState, Empty, KV, PageHeader, Segmented, Spinner, StatusBadge, Tech, Thumb, useApp, useCountdown } from "../ui";

const OPEN = ["pending_approval", "approved", "mandate_verified"];

function useWalletData() {
  const checkouts = useApi<Checkout[]>("/merchant/checkouts", { interval: 3000 });
  const mandates = useApi<Mandate[]>("/wallet/mandates", { interval: 3000 });
  const payments = useApi<Payment[]>("/bank/transactions", { interval: 3000 });
  const accounts = useApi<Account[]>("/bank/accounts", { interval: 5000 });
  const reload = () => Promise.all([checkouts.reload(), mandates.reload(), payments.reload(), accounts.reload()]);
  return { checkouts, mandates, payments, accounts, reload };
}

function evidenceChecks(c: Checkout, seconds: number): { name: string; state: CheckState; detail?: string }[] {
  const bindingProblem = c.evidence_problem === "checkout_binding_mismatch" || c.evidence_problem === "checkout_terms_changed";
  return [
    { name: "Merchant signature valid", state: c.evidence_problem === "invalid_checkout_signature" ? "fail" : "pass", detail: c.merchant_id },
    { name: "Terms unchanged since signing", state: bindingProblem ? "fail" : "pass", detail: bindingProblem ? "changed" : "hash match" },
    { name: "Within your budget", state: c.budget != null && c.total > c.budget ? "fail" : "pass", detail: c.budget != null ? `${money(c.total)} ≤ ${money(c.budget)}` : undefined },
    { name: "Offer still valid", state: seconds > 0 ? "pass" : "fail", detail: seconds > 0 ? `${Math.ceil(seconds / 60)} min left` : "expired" },
  ];
}

export function WalletReview() {
  const { notify } = useApp();
  const { go } = useNav();
  const { checkouts, mandates, payments, accounts, reload } = useWalletData();
  const [chosen, setChosen] = useState<string | null>(handoff.get("checkout"));
  const [busy, setBusy] = useState<"approve" | "reject" | "relay" | "pay" | null>(null);
  const [lastResult, setLastResult] = useState<WalletPaymentResult | null>(null);

  const all = checkouts.data ?? [];
  const open = all.filter((c) => OPEN.includes(c.status));
  const checkout = all.find((c) => c.id === chosen) ?? open[0];
  const countdown = useCountdown(checkout?.expires_at);
  const account = accounts.data?.find((a) => a.id === "account-demo") ?? accounts.data?.[0];
  const linked = (mandates.data ?? []).filter((m) => m.checkout_id === checkout?.id);
  const checkoutMandate = linked.find((m) => m.type === "CheckoutMandate");
  const paymentMandate = linked.find((m) => m.type === "PaymentMandate");
  const payment = (payments.data ?? []).find((p) => p.checkout_id === checkout?.id);

  const run = async (kind: NonNullable<typeof busy>, action: () => Promise<void>) => {
    setBusy(kind);
    try { await action(); } catch (e) { notify("bad", (e as Error).message); } finally { setBusy(null); await reload(); }
  };
  const relay = () => post(`/shopping/checkouts/${checkout!.id}/checkout-mandate`).then(() => notify("ok", "The merchant verified your signed approval."));
  const approve = () => run("approve", async () => {
    await post(`/wallet/reviews/${checkout!.id}/approve`, { credential_id: "credential-demo" });
    notify("ok", "Approved and signed. The Shopping Agent is sending your approval to the merchant.");
    await relay();
  });
  const reject = () => run("reject", async () => {
    await post(`/wallet/reviews/${checkout!.id}/reject`, { reason: "Shopper rejected the exact terms" });
    notify("info", "Purchase rejected. No payment can be made for this checkout.");
  });
  const pay = () => run("pay", async () => {
    const result = await post<WalletPaymentResult>("/wallet/payments", { payment_mandate_id: paymentMandate!.id, account_id: account?.id ?? "account-demo", idempotency_key: `pay-${paymentMandate!.id}` });
    setLastResult(result);
    if (result.payment.outcome === "approved") notify("ok", result.order ? "Payment approved and order completed." : `Payment approved, but the merchant did not complete the order: ${result.forward_error}`);
    else notify("bad", `Payment ${result.payment.outcome}: ${result.payment.reason?.replace(/_/g, " ")}`);
  });

  if (checkouts.loading) return <div className="row muted"><Spinner /> Loading your reviews…</div>;
  if (!checkout) {
    return (
      <>
        <PageHeader eyebrow="Secure Wallet · Seneviratne" title="Review & approve" />
        <Card><Empty icon={<WalletIcon />} title="Nothing to review">When the Shopping Agent prepares a checkout, it appears here for your approval.
          <div style={{ marginTop: 12 }}><button className="btn" onClick={() => go("assistant")}>Open Shopping assistant <ArrowRight /></button></div></Empty></Card>
      </>
    );
  }

  const item = checkout.items[0];
  const pending = checkout.status === "pending_approval";
  const sufficient = account ? account.balance >= checkout.total && checkout.total <= account.limit : false;
  // number of completed steps in the 5-step purchase progress
  const completedSteps = checkout.status === "completed" ? 5 : payment?.outcome === "approved" ? 4 : checkout.status === "mandate_verified" ? 3 : checkout.status === "approved" ? 2 : 0;
  const result = lastResult && lastResult.payment.checkout_id === checkout.id ? lastResult : null;
  const paymentDone = payment && payment.outcome !== "approved";

  return (
    <>
      <PageHeader eyebrow="Secure Wallet · Seneviratne" title="Review & approve purchase"
        description="This is the trusted surface. Check the exact terms below; only your approval creates signed payment evidence."
        actions={pending ? <Badge tone={countdown.seconds > 120 ? "warn" : "bad"} dot>Offer expires in <span className="mono">{countdown.label}</span></Badge> : payment && payment.outcome !== "approved" ? <Badge tone="bad" dot>Payment {payment.outcome}</Badge> : <StatusBadge status={checkout.status} />} />

      {open.length > 1 && (
        <div className="row wrap" style={{ marginBottom: 16 }}>
          <span className="subtle">Open reviews:</span>
          {open.map((c) => <button key={c.id} className={`chip ${c.id === checkout.id ? "on" : ""}`} style={c.id === checkout.id ? { borderColor: "var(--accent)", color: "var(--text)" } : undefined} onClick={() => setChosen(c.id)}>{c.items[0]?.name} · {money(c.total)}</button>)}
        </div>
      )}

      <div className="split">
        <div className="stack">
          <Card>
            <div className="stack">
              {checkout.evidence_verified || !pending
                ? <Alert tone="success">Verified merchant checkout from <b>{checkout.merchant_id}</b>. The terms below are exactly what the merchant signed.</Alert>
                : <Alert tone="error">The merchant's checkout evidence failed verification ({checkout.evidence_problem?.replace(/_/g, " ")}). Do not approve.</Alert>}

              <div>
                <div className="section-label">Your request vs. the merchant's offer</div>
                <div className="grid cols-2">
                  <div className="card card-pad" style={{ background: "var(--surface-2)" }}>
                    <div className="row between"><strong>You asked for</strong><Sparkles size={16} className="subtle" /></div>
                    <p className="muted" style={{ margin: "10px 0 14px", fontStyle: "italic" }}>"{checkout.original_intent}"</p>
                    <KV compact rows={[["Budget", checkout.budget != null ? money(checkout.budget) : "—"], ["Availability", "In stock only"]]} />
                  </div>
                  <div className="card card-pad highlight" style={{ background: "var(--surface-2)" }}>
                    <div className="row between"><strong>Merchant offer</strong><Badge tone="ok"><BadgeCheck />Signed</Badge></div>
                    <div className="row" style={{ margin: "12px 0" }}>
                      {item && <Thumb productId={item.product_id} name={item.name} size={52} />}
                      <div><div className="cell-title">{item?.name}</div><div className="cell-sub">Qty {item?.quantity} × {item ? money(item.unit_price) : ""} · {checkout.merchant_id}</div></div>
                    </div>
                    <div className="row between">
                      <span style={{ fontSize: 22, fontWeight: 650 }}>{money(checkout.total)} <small className="subtle" style={{ fontSize: 12 }}>{checkout.currency}</small></span>
                      {checkout.budget != null && checkout.total <= checkout.budget && <Badge tone="ok">{money(checkout.budget - checkout.total)} under budget</Badge>}
                    </div>
                  </div>
                </div>
              </div>

              <div>
                <div className="section-label">Payment method</div>
                <div className="offer selected" style={{ cursor: "default", gridTemplateColumns: "44px 1fr auto" }}>
                  <div className="thumb" style={{ width: 44, height: 44 }}><CreditCard size={20} /></div>
                  <div><div className="cell-title">Nexus demo account {account?.masked_number} <Badge tone="info">Primary</Badge></div>
                    <div className="cell-sub">Per-payment limit {account ? money(account.limit) : "—"} · daily limit {account ? money(account.daily_limit) : "—"}</div></div>
                  <div style={{ textAlign: "right" }}><div className="cell-title">{account ? money(account.balance) : "—"}</div>
                    <div className={sufficient ? "ok-text" : "bad-text"} style={{ fontSize: 12.5 }}>{sufficient ? "Sufficient funds" : "Insufficient funds or over limit"}</div></div>
                </div>
              </div>

              {pending && (
                <div className="stack" style={{ gap: 8 }}>
                  <button className="btn primary lg block" disabled={busy !== null || !checkout.evidence_verified || countdown.seconds === 0} onClick={approve}>
                    {busy === "approve" ? <Spinner /> : <ShieldCheck />} Approve exact terms ({money(checkout.total)})
                  </button>
                  <button className="btn ghost block" disabled={busy !== null} onClick={reject}>{busy === "reject" ? <Spinner /> : null}Reject purchase</button>
                </div>
              )}
              {checkout.status === "approved" && (
                <Alert tone="warn">Approved, but the merchant hasn't confirmed your signed approval yet.
                  <div style={{ marginTop: 10 }}><button className="btn sm" disabled={busy !== null} onClick={() => run("relay", relay)}>{busy === "relay" ? <Spinner /> : null}Send approval to merchant</button></div></Alert>
              )}
              {checkout.status === "mandate_verified" && !payment && (
                <button className="btn primary lg block" disabled={busy !== null || !paymentMandate || paymentMandate.status !== "user_authorized"} onClick={pay}>
                  {busy === "pay" ? <Spinner /> : <Landmark />} Pay {money(checkout.total)} with Mock Bank
                </button>
              )}
              {paymentDone && <Alert tone="error">The bank {payment.outcome} this payment ({payment.reason?.replace(/_/g, " ")}). This approval can't be reused; start a new request to try again.</Alert>}
              {(checkout.status === "completed" || result?.order) && (
                <Alert tone="success">Paid and ordered. Receipt <b className="mono">{payment?.receipt_reference ?? result?.payment.receipt_reference}</b>. The bank sent the result to your Wallet, which forwarded it to the merchant.
                  <div className="row" style={{ marginTop: 10 }}><button className="btn sm" onClick={() => go("bank-account")}>View receipt</button><button className="btn sm" onClick={() => go("trace")}>View audit trail</button></div></Alert>
              )}
              {checkout.status === "rejected" && <Alert tone="info">You rejected this purchase. No payment evidence was created.</Alert>}
              {checkout.status === "expired" && <Alert tone="warn">This offer expired before approval. Ask the Shopping Agent again for fresh terms.</Alert>}
            </div>
          </Card>
        </div>

        <aside className="stack sticky">
          <Card title="Security checks" icon={<ShieldCheck size={16} />} actions={<Badge tone={checkout.evidence_verified ? "ok" : "bad"}>{evidenceChecks(checkout, countdown.seconds).filter((c) => c.state === "pass").length}/4 passed</Badge>}>
            <Checks items={evidenceChecks(checkout, pending ? countdown.seconds : 1)} />
          </Card>
          <Card title="Progress" icon={<FileSignature size={16} />}>
            <div className="steps">
              {[
                ["Review exact terms", "Merchant-signed checkout shown here"],
                ["Approve & sign", "Your approval signs the checkout and payment mandates"],
                ["Merchant verifies", "Shopping Agent relays the checkout mandate"],
                ["Bank authorizes", "Deterministic checks, one debit only"],
                ["Order completed", "Wallet forwards the bank result to the merchant"],
              ].map(([title, text], i) => {
                const n = i + 1;
                const failed = (checkout.status === "rejected" || checkout.status === "expired") && n === 2 || (paymentDone && n === 4);
                const state = failed ? "failed" : n <= completedSteps ? "done" : n === completedSteps + 1 && checkout.status !== "rejected" && checkout.status !== "expired" ? "current" : "";
                return (
                  <div key={title} className={`step ${state}`}>
                    <div className="node">{failed ? <CircleX /> : state === "done" ? <CircleCheck /> : <CircleDashed />}</div>
                    <div><h4>{title}</h4><p>{text}</p></div>
                  </div>
                );
              })}
            </div>
          </Card>
          <Card title="Payment mandate" icon={<KeyRound size={16} />} actions={paymentMandate ? <StatusBadge status={paymentMandate.status} /> : <Badge tone="neutral">Awaiting approval</Badge>}>
            <KV compact rows={[
              ["Amount", <b>{money(checkout.total)}</b>],
              ["Payee", checkout.merchant_id],
              ["Signed by", paymentMandate?.signer_role ? "You (Trusted Surface)" : "Not yet signed"],
              ["Bound to checkout", <span className="mono">{shortId(checkout.id)}</span>],
            ]} />
            <Tech><div style={{ marginTop: 12 }}><KV compact rows={[["Checkout hash", <span className="mono">{checkout.checkout_hash.slice(0, 16)}…</span>], ["Mandate", <span className="mono">{paymentMandate?.id ?? "—"}</span>], ["Key", <span className="mono">{paymentMandate?.key_id ?? "—"}</span>]]} /></div></Tech>
          </Card>
        </aside>
      </div>
    </>
  );
}

type Filter = "all" | "signed" | "paid" | "closed";

export function Mandates() {
  const { checkouts, mandates, payments } = useWalletData();
  const [filter, setFilter] = useState<Filter>("all");
  const [chosen, setChosen] = useState<string | null>(handoff.get("checkout"));
  const rows = mandates.data ?? [];
  const byCheckout = useMemo(() => new Map((checkouts.data ?? []).map((c) => [c.id, c])), [checkouts.data]);
  const visible = rows.filter((m) => filter === "all" || (filter === "signed" && ["user_authorized", "merchant_verified"].includes(m.status)) || (filter === "paid" && m.status === "consumed") || (filter === "closed" && ["used", "void"].includes(m.status)));
  const checkoutId = chosen && byCheckout.has(chosen) ? chosen : rows[0]?.checkout_id;
  const checkout = checkoutId ? byCheckout.get(checkoutId) : undefined;
  const cm = rows.find((m) => m.checkout_id === checkoutId && m.type === "CheckoutMandate");
  const pm = rows.find((m) => m.checkout_id === checkoutId && m.type === "PaymentMandate");
  const payment = (payments.data ?? []).find((p) => p.checkout_id === checkoutId);
  const countdown = useCountdown(pm?.expires_at);

  const chain = [
    { label: "Shopping intent", icon: <Sparkles size={17} />, title: checkout ? `"${checkout.original_intent}"` : "—", sub: checkout?.budget != null ? `Budget ${money(checkout.budget)} · not a payment authority` : "", badge: <Badge tone="neutral">Context only</Badge> },
    { label: "Checkout mandate", icon: <Store size={17} />, title: checkout ? `${checkout.items[0]?.name} · ${money(checkout.total)}` : "—", sub: `Merchant ${checkout?.merchant_id ?? ""}`, badge: cm ? <StatusBadge status={cm.status} /> : <Badge tone="neutral">Not issued</Badge> },
    { label: "Payment mandate", icon: <KeyRound size={17} />, title: pm ? `Signed by you · ${money(checkout?.total ?? 0)}` : "—", sub: pm?.credential_id ? `Credential ${pm.credential_id}` : "", badge: pm ? <StatusBadge status={pm.status} /> : <Badge tone="neutral">Not issued</Badge> },
    { label: "Bank result", icon: <Landmark size={17} />, title: payment ? `${payment.outcome[0].toUpperCase()}${payment.outcome.slice(1)}${payment.receipt_reference ? ` · ${payment.receipt_reference}` : ""}` : "Not submitted", sub: payment?.reason ? payment.reason.replace(/_/g, " ") : "", badge: payment ? <StatusBadge status={payment.outcome} /> : <Badge tone="neutral">Pending</Badge> },
  ];
  const active = payment ? 3 : pm?.status === "user_authorized" ? 2 : cm ? 1 : 0;

  return (
    <>
      <PageHeader eyebrow="Secure Wallet · Seneviratne" title="Mandate vault" description="Every signed mandate, the purchase it's bound to, and the checks receivers run before trusting it." />
      {!rows.length ? <Card><Empty icon={<FileSignature />} title="No mandates yet">Mandates appear once you approve a purchase in the Wallet.</Empty></Card> : (
        <div className="stack">
          <div className="split-wide">
            <Card title="Mandate chain" subtitle={checkout ? `Checkout ${shortId(checkout.id)}` : undefined} icon={<Lock size={16} />}>
              <div className="chain">
                {chain.map((link, i) => (
                  <div key={link.label}>
                    <div className={`chain-link ${i === active ? "active" : ""}`}>
                      <div className="icon">{link.icon}</div>
                      <div><div className="label">Step {i + 1} · {link.label}</div><div className="cell-title">{link.title}</div>{link.sub && <div className="cell-sub">{link.sub}</div>}</div>
                      {link.badge}
                    </div>
                    {i < chain.length - 1 && <div className="chain-arrow"><ArrowDown size={14} /></div>}
                  </div>
                ))}
              </div>
            </Card>
            <Card title="Receiver verification" icon={<ShieldCheck size={16} />} subtitle="What the merchant and bank check before acting">
              <Checks items={[
                { name: "Schema version", state: pm ? "pass" : "wait", detail: pm?.schema_version },
                { name: "Signed by Trusted Surface key", state: pm?.signer_role ? "pass" : "wait", detail: pm?.key_id ?? undefined },
                { name: "Bound to exact checkout", state: pm && checkout ? (pm.checkout_hash === checkout.checkout_hash ? "pass" : "fail") : "wait", detail: pm ? `${pm.checkout_hash.slice(0, 10)}…` : undefined },
                { name: "Merchant verified checkout mandate", state: cm?.status === "merchant_verified" ? "pass" : cm ? "wait" : "wait" },
                { name: "Expiry window", state: !pm ? "wait" : pm.status === "consumed" || countdown.seconds > 0 ? "pass" : "fail", detail: pm?.status === "consumed" ? "used in time" : pm ? `${countdown.label} left` : undefined },
              ]} />
            </Card>
          </div>
          <Card title="Issued mandates" actions={<Segmented label="Filter mandates" value={filter} onChange={setFilter} options={[{ value: "all", label: `All (${rows.length})` }, { value: "signed", label: "Signed" }, { value: "paid", label: "Paid" }, { value: "closed", label: "Closed" }]} />} bodyClass="table-wrap">
            <table>
              <thead><tr><th>Mandate</th><th>Type</th><th>Purchase</th><th className="num">Amount</th><th>Issued</th><th>Status</th></tr></thead>
              <tbody>
                {visible.map((m) => {
                  const c = byCheckout.get(m.checkout_id);
                  return (
                    <tr key={m.id} className={m.checkout_id === checkoutId ? "selected" : ""} onClick={() => setChosen(m.checkout_id)} style={{ cursor: "pointer" }}>
                      <td className="mono">{shortId(m.id)}</td>
                      <td><span className="row" style={{ gap: 6 }}>{m.type === "PaymentMandate" ? <ReceiptText size={15} className="subtle" /> : <Package size={15} className="subtle" />}{m.type === "PaymentMandate" ? "Payment" : "Checkout"}</span></td>
                      <td><div className="cell-title">{c?.items[0]?.name ?? "—"}</div><div className="cell-sub">{c?.merchant_id}</div></td>
                      <td className="num">{c ? money(c.total) : "—"}</td>
                      <td className="subtle">{relative(m.expires_at ? new Date(new Date(m.expires_at).getTime() - 600000).toISOString() : null)}</td>
                      <td><StatusBadge status={m.status} /></td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
            {!visible.length && <Empty title="No mandates in this filter" />}
          </Card>
        </div>
      )}
    </>
  );
}

