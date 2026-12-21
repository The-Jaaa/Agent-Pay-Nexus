/** Wallet payment sheet, security indicators and decision progress. */

import { useEffect, useState } from "react";
import { Empty, money } from "../components";
import { DEFAULT_CURRENCY } from "../constants";
import {
  CHECKOUT_REJECTED_PREFIX,
  HASH_PREVIEW_LENGTH,
  MANDATE_VERIFICATION,
  MILLISECONDS_PER_SECOND,
  ORDER_COMPLETED,
  ORDER_CONFIRMED_PREFIX,
  ORDER_REJECTED_PREFIX,
  PAYMENT_OUTCOME,
  REVIEW_STATUS,
} from "./constants";
import { Check, Chip, countdown, millisecondsLeft, reviewStatus, shortId } from "./model";
import type { Approval, Tone, WalletReview } from "./model";
import {
  Check as CheckIcon,
  CheckCircle2,
  Circle,
  Clock3,
  LockKeyhole,
  ShieldCheck,
  X,
  XCircle,
} from "lucide-react";

type Props = {
  reviews: WalletReview[];
  checkoutId?: string;
  results: Record<string, Approval>;
  busy: boolean;
  inspector: boolean;
  message: string;
  onDecide: (row: WalletReview, approval: boolean) => void;
};

type Step = { title: string; detail: string; state: "done" | "current" | "failed" | "todo" };

function decisionSteps(review: WalletReview, result?: Approval): Step[] {
  // The decision just made counts straight away, before the review list reloads.
  const status = result?.decision ?? review.approval_status ?? review.status;
  const decided = status !== REVIEW_STATUS.pending;
  const approved = status === REVIEW_STATUS.approved;
  const verified = result?.mandate_verification;
  const payment = result?.payment_outcome;
  const order = result?.order;
  const after = (done: boolean, failed: boolean, known: boolean): Step["state"] =>
    failed ? "failed" : done ? "done" : known ? "current" : "todo";
  return [
    {
      title: "Review exact terms",
      detail: "Merchant-signed checkout shown here",
      state: decided ? "done" : "current",
    },
    {
      title: "Approve & sign",
      detail: approved
        ? "You signed the checkout and payment mandates"
        : status === REVIEW_STATUS.rejected
          ? "You rejected the purchase. Nothing was signed."
          : "Your approval signs the checkout and payment mandates",
      state: status === REVIEW_STATUS.rejected ? "failed" : approved ? "done" : "todo",
    },
    {
      title: "Merchant verifies",
      detail: verified ? `Checkout mandate ${verified}` : "Shopping Agent relays the checkout mandate",
      state: approved
        ? after(
            verified === MANDATE_VERIFICATION.accepted,
            verified === MANDATE_VERIFICATION.rejected,
            Boolean(result),
          )
        : "todo",
    },
    {
      title: "Bank authorizes",
      detail:
        payment && payment !== PAYMENT_OUTCOME.notSubmitted
          ? `Payment ${payment}`
          : "Deterministic checks, one debit only",
      state:
        verified === MANDATE_VERIFICATION.accepted
          ? after(
              payment === PAYMENT_OUTCOME.approved,
              payment === PAYMENT_OUTCOME.declined || payment === PAYMENT_OUTCOME.rejected,
              true,
            )
          : "todo",
    },
    {
      title: "Order completed",
      detail: order?.order_id
        ? `Order ${order.order_id}`
        : order?.reason
          ? `Not completed: ${order.reason.replaceAll("_", " ")}`
          : "Wallet forwards the bank result to the merchant",
      state: payment
        ? after(order?.status === ORDER_COMPLETED, Boolean(order && order.status !== ORDER_COMPLETED), true)
        : "todo",
    },
  ];
}

/** Show exact checkout terms, their review indicators and the available shopper decisions. */
export function Review({ reviews, checkoutId, results, busy, inspector, message, onDecide }: Props) {
  const [selectedId, setSelectedId] = useState<string>();
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    const timer = window.setInterval(() => setNow(Date.now()), MILLISECONDS_PER_SECOND);
    return () => window.clearInterval(timer);
  }, []);

  const pending = reviews.filter((row) => row.approval_status === REVIEW_STATUS.pending);
  const selected = reviews.find((row) => row.id === (selectedId ?? checkoutId)) ?? pending[0] ?? reviews[0];

  if (!selected) {
    return (
      <section className="card">
        <h2>Review & approve purchase</h2>
        <Empty text="No checkout is waiting for review. Start a purchase in the Shopper workspace." />
      </section>
    );
  }

  const remainingMs = millisecondsLeft(selected.expires_at, now);
  const expired = remainingMs !== null && remainingMs <= 0;
  const isPending = selected.approval_status === REVIEW_STATUS.pending && !results[selected.id];
  const status = reviewStatus(selected);
  const { budget, items } = selected;
  const withinBudget = budget != null && Number(selected.total) <= Number(budget);
  // These indicators describe the received checkout. The service enforces the actual security checks.
  const checks = [
    {
      ok: Boolean(selected.merchant_evidence),
      label: "Merchant signature present",
      value: selected.merchant_id ?? "merchant",
    },
    {
      ok: Boolean(selected.checkout_hash),
      label: "Terms bound to checkout",
      value: selected.checkout_hash ? `${selected.checkout_hash.slice(0, HASH_PREVIEW_LENGTH)}…` : "missing",
    },
    {
      ok: !expired,
      label: "Offer still valid",
      value: remainingMs === null ? "no expiry" : expired ? "expired" : `${countdown(remainingMs)} left`,
    },
  ];
  const isConfirmed = message.startsWith(ORDER_CONFIRMED_PREFIX);
  const isRejected =
    message.startsWith(ORDER_REJECTED_PREFIX) || message.startsWith(CHECKOUT_REJECTED_PREFIX);
  const others = reviews.filter((row) => row.id !== selected.id);

  return (
    <div className="wallet-review">
      <div className="wallet-main">
        <section className="card wallet-sheet">
          <div className="wallet-sheet-heading">
            <div className="wallet-sheet-icon">
              <LockKeyhole size={23} strokeWidth={1.7} aria-hidden="true" />
            </div>
            <div>
              <span className="wallet-sheet-brand">Secure Wallet</span>
              <h2>Review & approve purchase</h2>
            </div>
            {isPending && remainingMs !== null && (
              <span className="inline-icon">
                <Clock3 size={15} aria-hidden="true" />
                <Chip
                  tone={expired ? "bad" : "warn"}
                  label={expired ? "Offer expired" : `Offer expires in ${countdown(remainingMs)}`}
                />
              </span>
            )}
          </div>
          {inspector && (
            <p className="helper">
              This is the trusted surface. Check the exact terms below; only your approval creates signed
              payment evidence.
            </p>
          )}
          <div className="wallet-offer">
            <div className="row">
              <div className="wallet-payee">
                <span className="helper">Payee</span>
                <strong>{selected.merchant_id ?? "—"}</strong>
              </div>
              <Chip {...status} />
            </div>
            <strong className="wallet-total">
              {money(selected.total)} <small>{selected.currency ?? DEFAULT_CURRENCY}</small>
            </strong>
            {items && items.length > 0 && (
              <div className="wallet-offer-items">
                <span className="helper">Items (from the merchant's checkout)</span>
                <ul>
                  {items.map((item) => (
                    <li key={item.product_id}>
                      {item.name} × {item.quantity} — {money(item.unit_price)}
                    </li>
                  ))}
                </ul>
              </div>
            )}
            <dl>
              {budget != null && (
                <div>
                  <dt>Your budget:</dt>
                  <dd className="wallet-budget">
                    <span>{money(budget)}</span>
                    <Chip
                      label={withinBudget ? "Within budget" : "Over budget"}
                      tone={withinBudget ? "ok" : "bad"}
                    />
                  </dd>
                </div>
              )}
              <div>
                <dt>Checkout</dt>
                <dd>{shortId(selected.id)}</dd>
              </div>
              <div>
                <dt>Price held until</dt>
                <dd>
                  {selected.expires_at ? new Date(selected.expires_at).toLocaleTimeString() : "Unavailable"}
                </dd>
              </div>
            </dl>
          </div>
          {message && (
            <p
              className={`notice wallet-result ${isConfirmed ? "confirmed" : isRejected ? "declined" : ""}`}
              role="status"
            >
              {isConfirmed ? (
                <CheckCircle2 size={21} aria-hidden="true" />
              ) : isRejected ? (
                <XCircle size={21} aria-hidden="true" />
              ) : null}
              {message}
            </p>
          )}
          {isPending && (
            <div className="wallet-actions">
              <button
                className="primary wide"
                disabled={busy || expired}
                onClick={() => onDecide(selected, true)}
              >
                <LockKeyhole size={16} aria-hidden="true" />
                Approve exact terms
              </button>
              <button className="wallet-reject" disabled={busy} onClick={() => onDecide(selected, false)}>
                Reject purchase
              </button>
            </div>
          )}
          {inspector && (
            <>
              <div className="wallet-verified">
                <ShieldCheck size={17} aria-hidden="true" /> {selected.merchant_evidence} from{" "}
                {selected.merchant_id ?? "the merchant"}. The signature covers the checkout ID, payee, total,
                currency and expiry.
              </div>
              <div className="inspector-data">
                <span>Review: {selected.review_id ?? "—"}</span>
                <span>Checkout: {selected.id}</span>
                <span>Trace: {selected.trace_id ?? "—"}</span>
                <span>Checkout hash: {selected.checkout_hash ?? "—"}</span>
              </div>
            </>
          )}
        </section>
        {others.length > 0 && (
          <section className="card">
            <h2>Other checkouts</h2>
            <ul className="wallet-list">
              {others.map((row) => (
                <li key={row.id}>
                  <button type="button" className="wallet-pick" onClick={() => setSelectedId(row.id)}>
                    <span>
                      {row.items?.[0]?.name ?? shortId(row.id)} · {row.merchant_id ?? "merchant"}
                    </span>
                    <strong>{money(row.total)}</strong>
                    <Chip {...reviewStatus(row)} />
                  </button>
                </li>
              ))}
            </ul>
          </section>
        )}
      </div>
      <aside className="wallet-side">
        <section className="card">
          <div className="row">
            <h2>Security checks</h2>
            <Chip
              tone={checks.every((check) => check.ok) ? "ok" : "bad"}
              label={`${checks.filter((check) => check.ok).length}/${checks.length} passed`}
            />
          </div>
          <ul className="wallet-checks">
            {checks.map((check) => (
              <Check key={check.label} {...check} />
            ))}
          </ul>
        </section>
        <section className="card">
          <h2>Progress</h2>
          <ol className="wallet-steps" aria-label="Payment progress">
            {decisionSteps(selected, results[selected.id]).map((step) => {
              const Icon =
                step.state === "done"
                  ? CheckIcon
                  : step.state === "failed"
                    ? X
                    : step.state === "current"
                      ? Clock3
                      : Circle;
              return (
                <li key={step.title} className={step.state}>
                  <span aria-hidden="true">
                    <Icon size={16} />
                  </span>
                  <div>
                    <strong>{step.title}</strong>
                    <p>{step.detail}</p>
                  </div>
                </li>
              );
            })}
          </ol>
        </section>
        {inspector && (
          <section className="card">
            <div className="row">
              <h2>Payment mandate</h2>
              <Chip {...(isPending ? { label: "Awaiting approval", tone: "warn" as Tone } : status)} />
            </div>
            <dl>
              <div>
                <dt>Amount</dt>
                <dd>{money(selected.total)}</dd>
              </div>
              <div>
                <dt>Payee</dt>
                <dd>{selected.merchant_id ?? "—"}</dd>
              </div>
              <div>
                <dt>Signed by</dt>
                <dd>
                  {selected.approval_status === REVIEW_STATUS.approved
                    ? "You, on the trusted surface"
                    : "Not yet signed"}
                </dd>
              </div>
              <div>
                <dt>Bound to checkout</dt>
                <dd>{shortId(selected.id)}</dd>
              </div>
            </dl>
          </section>
        )}
      </aside>
    </div>
  );
}
