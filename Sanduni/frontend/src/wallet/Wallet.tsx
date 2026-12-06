import { useCallback, useEffect, useState } from "react";
import { api } from "../api";
import type { Mandate } from "../api";
import { ErrorBox } from "../components";
import { MandateVault } from "./MandateVault";
import { Review } from "./Review";
import type { Approval, WalletReview } from "./model";
import "./wallet.css";

type View = "Review & approve" | "Mandate vault";

export function Wallet({ inspector, checkoutId }: { inspector: boolean; checkoutId?: string }) {
  const [view, setView] = useState<View>("Review & approve");
  const [reviews, setReviews] = useState<WalletReview[]>([]);
  const [mandates, setMandates] = useState<Mandate[]>([]);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [results, setResults] = useState<Record<string, Approval>>({});
  const [busy, setBusy] = useState(false);

  const load = useCallback(async () => {
    const [nextReviews, nextMandates] = await Promise.all([
      api<WalletReview[]>("/wallet/reviews"), api<Mandate[]>("/wallet/mandates"),
    ]);
    setReviews(nextReviews);
    setMandates(nextMandates);
  }, []);
  useEffect(() => { load().catch(cause => setError(cause.message)); }, [load]);

  async function decide(row: WalletReview, approval: boolean) {
    setError("");
    setMessage("");
    setBusy(true);
    try {
      const result = await api<Approval>(`/wallet/reviews/${row.review_id ?? row.id}/${approval ? "approve" : "reject"}`, {
        method: "POST",
        body: JSON.stringify(approval ? {} : { reason: "User rejected the exact terms" }),
      }, row.trace_id);
      setResults(previous => ({ ...previous, [row.id]: { ...result, decision: approval ? "approved" : "rejected" } }));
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

  return <div className="wallet-module">
    <nav className="wallet-views" aria-label="Secure Wallet views">
      {(["Review & approve", "Mandate vault"] as View[]).map(name => <button key={name} type="button"
        className={view === name ? "active" : ""} aria-pressed={view === name} onClick={() => setView(name)}>{name}</button>)}
    </nav>
    <ErrorBox error={error} />
    {view === "Review & approve"
      ? <Review reviews={reviews} checkoutId={checkoutId} results={results} busy={busy} inspector={inspector}
          message={message} onDecide={decide} />
      : <MandateVault reviews={reviews} mandates={mandates} inspector={inspector} />}
  </div>;
}
