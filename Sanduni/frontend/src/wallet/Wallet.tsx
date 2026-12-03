import { useCallback, useEffect, useState } from "react";
import { api } from "../api";
import type { Checkout, Mandate } from "../api";
import { Empty, ErrorBox, money, Status } from "../components";

type Approval = {
  mandate_verification: string;
  payment_outcome: string;
  order?: { order_id?: string; status: string; reason?: string };
};

export function Wallet({ inspector, checkoutId }: { inspector: boolean; checkoutId?: string }) {
  const [reviews, setReviews] = useState<Checkout[]>([]);
  const [mandates, setMandates] = useState<Mandate[]>([]);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const load = useCallback(async () => {
    const [nextReviews, nextMandates] = await Promise.all([
      api<Checkout[]>("/wallet/reviews"), api<Mandate[]>("/wallet/mandates"),
    ]);
    setReviews(nextReviews);
    setMandates(nextMandates);
  }, []);
  useEffect(() => { load().catch(error => setError(error.message)); }, [load]);

  async function decide(row: Checkout, approval: boolean) {
    setError("");
    setMessage("");
    setBusy(true);
    try {
      const result = await api<Approval>(`/wallet/reviews/${row.review_id ?? row.id}/${approval ? "approve" : "reject"}`, {
        method: "POST",
        body: JSON.stringify(approval ? {} : { reason: "User rejected the exact terms" }),
      }, row.trace_id);
      if (!approval) {
        setMessage("Checkout rejected. No payment was submitted.");
      } else if (result.order?.status === "completed") {
        setMessage(`Order confirmed: ${result.order.order_id}`);
      } else if (result.order?.reason) {
        setMessage(`Order rejected: ${result.order.reason.replaceAll("_", " ")}.`);
      } else if (result.payment_outcome === "not_submitted") {
        setMessage(`Merchant verification ${result.mandate_verification}. No payment was submitted.`);
      } else {
        setMessage("Approval recorded.");
      }
      await load();
    } catch (cause) {
      setError((cause as Error).message);
    } finally {
      setBusy(false);
    }
  }

  const shownReviews = checkoutId ? reviews.filter(row => row.id === checkoutId) : reviews;
  return <>
    <div className="notice">Review the merchant, total and expiry before approving.</div>
    <ErrorBox error={error} />
    {message && <p className="notice" role="status">{message}</p>}
    <div className="two-col">
      <section>
        <h2>Purchase reviews</h2>
        {shownReviews.map(row => <article className="card review" key={row.id}>
          <div className="row"><h3>Checkout {row.id.slice(-6)}</h3><Status value={row.approval_status ?? row.status} /></div>
          <dl>
            <div><dt>Merchant</dt><dd>{row.merchant_id ?? row.merchant_evidence}</dd></div>
            <div><dt>Total</dt><dd>{money(row.total)}</dd></div>
            <div><dt>Expires</dt><dd>{row.expires_at ? new Date(row.expires_at).toLocaleTimeString() : "Unavailable"}</dd></div>
          </dl>
          {row.approval_status === "pending" && <div className="actions">
            <button className="primary" disabled={busy} onClick={() => decide(row, true)}>Approve exact terms</button>
            <button className="danger" disabled={busy} onClick={() => decide(row, false)}>Reject</button>
          </div>}
        </article>)}
        {!shownReviews.length && <Empty text="No checkout is waiting for review." />}
      </section>
      <section>
        <h2>Mandate vault</h2>
        {mandates.map(row => <article className="card compact" key={row.id}>
          <div className="row"><strong>{row.type}</strong><Status value={row.status} /></div>
          <p>Checkout {row.checkout_id.slice(-8)}</p>
          {inspector && <div className="inspector-data"><span>Signer role: {row.signer_role}</span><span>Key reference: {row.key_id}</span></div>}
        </article>)}
        {!mandates.length && <Empty text="Approved mandates will appear here." />}
      </section>
    </div>
  </>;
}
