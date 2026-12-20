import { useState } from "react";
import type { Mandate } from "../api";
import { Empty, money } from "../components";
import { Check, Chip, mandateStatus, reviewStatus, short } from "./model";
import type { WalletReview } from "./model";

type Filter = "All" | "Signed" | "Paid";

function matches(filter: Filter, row: Mandate) {
  if (filter === "Signed") return row.status === "user_authorized";
  if (filter === "Paid") return row.status === "consumed";
  return true;
}

export function MandateVault({ reviews, mandates, inspector }: { reviews: WalletReview[]; mandates: Mandate[]; inspector: boolean }) {
  const [filter, setFilter] = useState<Filter>("All");
  const [selectedId, setSelectedId] = useState<string>();
  const byCheckout = new Map(reviews.map(row => [row.id, row]));
  const checkouts = [...new Set(mandates.map(row => row.checkout_id))];
  const chosen = selectedId && checkouts.includes(selectedId) ? selectedId : checkouts[0];

  if (!chosen) {
    return <section className="card"><h2>Mandate vault</h2>
      <Empty text="Approved mandates will appear here after you approve a checkout." /></section>;
  }

  const review = byCheckout.get(chosen);
  const chain = mandates.filter(row => row.checkout_id === chosen);
  const checkoutMandate = chain.find(row => row.type === "CheckoutMandate");
  const paymentMandate = chain.find(row => row.type === "PaymentMandate");
  const paid = paymentMandate?.status === "consumed";
  const rows = mandates.filter(row => matches(filter, row));

  return <>
    <div className="wallet-vault">
      <section className="card">
        <div className="row">
          <div><h2>Mandate chain</h2><p className="helper">Checkout {short(chosen)}</p></div>
          {checkouts.length > 1 && <label className="wallet-select">Checkout
            <select value={chosen} onChange={event => setSelectedId(event.target.value)}>
              {checkouts.map(id => <option key={id} value={id}>{short(id)}{byCheckout.get(id) ? ` · ${money(byCheckout.get(id)!.total)}` : ""}</option>)}
            </select>
          </label>}
        </div>
        <ol className="wallet-chain" aria-label="Mandate chain">
          <li>
            <span className="wallet-step">Step 1 · Merchant checkout</span>
            <strong>{review ? `${money(review.total)} · ${review.merchant_id ?? "merchant"}` : `Checkout ${short(chosen)}`}</strong>
            <p>{review?.merchant_evidence ?? "Merchant-signed checkout"}</p>
            {review && <Chip {...reviewStatus(review)} />}
          </li>
          <li>
            <span className="wallet-step">Step 2 · Checkout mandate</span>
            <strong>{checkoutMandate ? "Signed by you on the trusted surface" : "Not issued"}</strong>
            <p>Sent through the Shopping Agent for the merchant to verify</p>
            {checkoutMandate && <Chip {...mandateStatus(checkoutMandate)} />}
          </li>
          <li className={paid ? "final" : ""}>
            <span className="wallet-step">Step 3 · Payment mandate</span>
            <strong>{paymentMandate ? `${paid ? "Used for payment" : "Signed, not used for a payment"}${review ? ` · ${money(review.total)}` : ""}` : "Not issued"}</strong>
            <p>{paid ? "The bank approved and consumed this mandate. It cannot be used again." : "Single use. Consumed only when the bank approves the payment."}</p>
            {paymentMandate && <Chip {...mandateStatus(paymentMandate)} />}
          </li>
        </ol>
      </section>
      <section className="card">
        <h2>Receiver verification</h2>
        <p className="helper">What the merchant and bank check before acting</p>
        <ul className="wallet-checks">
          <Check ok={chain.length > 0} label="Signed by the trusted surface key" value={chain[0]?.key_id ?? "—"} />
          <Check ok={chain.length > 0} label="Signer role" value={chain[0]?.signer_role ?? "—"} />
          <Check ok={Boolean(review?.checkout_hash)} label="Bound to exact checkout" value={review?.checkout_hash ? `${review.checkout_hash.slice(0, 10)}…` : short(chosen)} />
          <Check ok={Boolean(paymentMandate)} label="Payment mandate single use" value={paid ? "consumed" : paymentMandate ? "unused" : "not issued"} />
        </ul>
        {inspector && <div className="inspector-data">{chain.map(row => <span key={row.id}>{row.type}: {row.id} · key {row.key_id}</span>)}</div>}
      </section>
    </div>
    <section className="card">
      <div className="row">
        <h2>Issued mandates</h2>
        <div className="wallet-filters" role="group" aria-label="Filter mandates">
          {(["All", "Signed", "Paid"] as Filter[]).map(name => <button key={name} type="button" aria-pressed={filter === name}
            className={filter === name ? "active" : ""} onClick={() => setFilter(name)}>
            {name}{name === "All" ? ` (${mandates.length})` : ""}</button>)}
        </div>
      </div>
      <div className="table-wrap" tabIndex={0} role="region" aria-label="Issued mandates">
        <table>
          <thead><tr><th>Mandate</th><th>Type</th><th>Checkout</th><th>Amount</th><th>Status</th></tr></thead>
          <tbody>{rows.map(row => <tr key={row.id}>
            <td><code>{short(row.id)}</code></td>
            <td>{row.type === "PaymentMandate" ? "Payment" : "Checkout"}</td>
            <td><button type="button" className="wallet-link" onClick={() => setSelectedId(row.checkout_id)}>{short(row.checkout_id)}</button></td>
            <td>{byCheckout.get(row.checkout_id) ? money(byCheckout.get(row.checkout_id)!.total) : "—"}</td>
            <td><Chip {...mandateStatus(row)} /></td>
          </tr>)}</tbody>
        </table>
        {!rows.length && <Empty text="No mandate matches this filter." />}
      </div>
    </section>
  </>;
}
