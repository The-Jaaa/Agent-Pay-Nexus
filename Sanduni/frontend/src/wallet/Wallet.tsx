/** Secure Wallet workspace, API calls, and feedback for decisions. */

import { useCallback, useEffect, useState } from "react";
import { api } from "../api";
import type { Mandate } from "../api";
import { ErrorBox } from "../components";
import {
  CHECKOUT_REJECTED_PREFIX,
  DECISION_REJECTION_REASON,
  ORDER_COMPLETED,
  ORDER_CONFIRMED_PREFIX,
  ORDER_REJECTED_PREFIX,
  PAYMENT_OUTCOME,
  REVIEW_STATUS,
  WALLET_VIEW,
} from "./constants";
import { MandateVault } from "./MandateVault";
import { Review } from "./Review";
import type { Approval, WalletReview } from "./model";
import "./wallet.css";

type View = (typeof WALLET_VIEW)[keyof typeof WALLET_VIEW];

function requestError(cause: unknown, fallback: string): string {
  return cause instanceof Error && cause.message ? cause.message : fallback;
}

/** Render the Wallet workspace and coordinate reviews, decisions, and mandate updates. */
export function Wallet({ inspector, checkoutId }: { inspector: boolean; checkoutId?: string }) {
  const [view, setView] = useState<View>(WALLET_VIEW.review);
  const [reviews, setReviews] = useState<WalletReview[]>([]);
  const [mandates, setMandates] = useState<Mandate[]>([]);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [results, setResults] = useState<Record<string, Approval>>({});
  const [busy, setBusy] = useState(false);

  const load = useCallback(
    () =>
      Promise.all([api<WalletReview[]>("/wallet/reviews"), api<Mandate[]>("/wallet/mandates")]).then(
        ([nextReviews, nextMandates]) => {
          setReviews(nextReviews);
          setMandates(nextMandates);
        },
      ),
    [],
  );
  useEffect(() => {
    void load().catch((cause: unknown) =>
      setError(requestError(cause, "Could not load Wallet reviews. Try again.")),
    );
  }, [load]);

  async function decide(review: WalletReview, approve: boolean) {
    setError("");
    setMessage("");
    const reviewId = review.review_id ?? review.id;
    if (!reviewId.trim()) {
      setError("Choose a checkout before submitting a decision.");
      return;
    }
    setBusy(true);
    try {
      const result = await api<Approval>(
        `/wallet/reviews/${reviewId}/${approve ? "approve" : "reject"}`,
        {
          method: "POST",
          body: JSON.stringify(approve ? {} : { reason: DECISION_REJECTION_REASON }),
        },
        review.trace_id,
      );
      setResults((previous) => ({
        ...previous,
        [review.id]: { ...result, decision: approve ? REVIEW_STATUS.approved : REVIEW_STATUS.rejected },
      }));
      if (!approve) {
        setMessage(CHECKOUT_REJECTED_PREFIX + " No payment was submitted.");
      } else if (result.order?.status === ORDER_COMPLETED) {
        setMessage(`${ORDER_CONFIRMED_PREFIX} ${result.order.order_id}`);
      } else if (result.order?.reason) {
        setMessage(`${ORDER_REJECTED_PREFIX} ${result.order.reason.replaceAll("_", " ")}.`);
      } else if (result.payment_outcome === PAYMENT_OUTCOME.notSubmitted) {
        setMessage(`Merchant verification ${result.mandate_verification}. No payment was submitted.`);
      } else {
        setMessage("Approval recorded.");
      }
      await load();
    } catch (cause) {
      setError(requestError(cause, "Could not save the checkout decision. Try again."));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="wallet-module">
      <nav className="wallet-views" aria-label="Secure Wallet views">
        {Object.values(WALLET_VIEW).map((name) => (
          <button
            key={name}
            type="button"
            className={view === name ? "active" : ""}
            aria-pressed={view === name}
            onClick={() => setView(name)}
          >
            {name}
          </button>
        ))}
      </nav>
      <ErrorBox error={error} />
      {view === WALLET_VIEW.review ? (
        <Review
          reviews={reviews}
          checkoutId={checkoutId}
          results={results}
          busy={busy}
          inspector={inspector}
          message={message}
          onDecide={decide}
        />
      ) : (
        <MandateVault reviews={reviews} mandates={mandates} inspector={inspector} />
      )}
    </div>
  );
}
