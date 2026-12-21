/** Shopping progress, payment outcome and past request views. */

import { useEffect } from "react";
import { PROGRESS_POLL_INTERVAL_MS, PROGRESS_STEP, SESSION_STATUS } from "./constants";
import { Empty, money } from "../components";
import { interpretationLabel, lineTotal, stepLabel, TERMINAL } from "./model";
import { StatusChip } from "./StatusChip";
import type { Progress, RequestRecord } from "./model";
import {
  CheckCircle2,
  CircleHelp,
  CreditCard,
  MessageSquare,
  RefreshCw,
  Search,
  ShoppingCart,
  WalletCards,
  XCircle,
} from "lucide-react";

type Props = {
  requests: RequestRecord[];
  current?: RequestRecord;
  progress: Progress[];
  onRefresh: () => void;
  onOpen: (id: string) => void;
  onWallet: (checkoutId: string) => void;
  onAssistant: () => void;
};

const stepIcons = {
  [PROGRESS_STEP.catalogueSearch]: Search,
  [PROGRESS_STEP.clarificationRequired]: CircleHelp,
  [PROGRESS_STEP.checkoutPending]: ShoppingCart,
  [PROGRESS_STEP.walletHandoff]: WalletCards,
  [PROGRESS_STEP.checkoutAccepted]: CreditCard,
  [PROGRESS_STEP.completed]: CheckCircle2,
  [PROGRESS_STEP.checkoutRejected]: XCircle,
  [PROGRESS_STEP.paymentRejected]: XCircle,
};

function time(value: string) {
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? "" : date.toLocaleTimeString();
}

// The agent records why a payment failed on its "payment_rejected" step.
function rejectionReason(progress: Progress[]) {
  const row = [...progress].reverse().find((item) => item.step === PROGRESS_STEP.paymentRejected);
  return (
    row?.message.trim().replace(/\.?$/, ".") ?? "The payment was declined or the Merchant rejected the order."
  );
}

function Outcome({
  record,
  progress,
  onWallet,
}: {
  record: RequestRecord;
  progress: Progress[];
  onWallet: (id: string) => void;
}) {
  const { status, checkoutId } = record;
  if (status === SESSION_STATUS.completed) {
    return (
      <div className="outcome ok" role="status">
        Order completed. The bank approved the payment and the Merchant confirmed the order.
      </div>
    );
  }
  if (status === SESSION_STATUS.checkoutRejected) {
    return (
      <div className="outcome bad" role="status">
        You rejected this checkout in the Secure Wallet. Nothing was paid.
      </div>
    );
  }
  if (status === SESSION_STATUS.paymentRejected) {
    return (
      <div className="outcome bad" role="status">
        {rejectionReason(progress)} No order was created.
      </div>
    );
  }
  if (status === SESSION_STATUS.noOffers) {
    return (
      <div className="outcome warn" role="status">
        No offer matched this request. Start a new request in the Assistant.
      </div>
    );
  }
  if (status === SESSION_STATUS.clarificationRequired) {
    return (
      <div className="outcome warn" role="status">
        {record.session.clarification ?? "The agent needs a clearer request."}
      </div>
    );
  }
  if (status === SESSION_STATUS.awaitingWalletApproval && checkoutId) {
    return (
      <div className="outcome warn" role="status">
        Waiting for your approval in the Secure Wallet.
        <button type="button" className="link" onClick={() => onWallet(checkoutId)}>
          Open Secure Wallet
        </button>
      </div>
    );
  }
  if (status === SESSION_STATUS.approvedForPayment) {
    return (
      <div className="outcome ok" role="status">
        You approved the checkout. The Merchant accepted the mandate and payment is in progress.
      </div>
    );
  }
  return null;
}

/** Display the current request, workflow timeline and saved request history. */
export function Activity({ requests, current, progress, onRefresh, onOpen, onWallet, onAssistant }: Props) {
  const live = Boolean(current) && !TERMINAL.has(current?.status ?? "");

  useEffect(() => {
    if (!live) return;
    const timer = window.setInterval(onRefresh, PROGRESS_POLL_INTERVAL_MS);
    return () => window.clearInterval(timer);
  }, [live, onRefresh]);

  if (!current) {
    return (
      <section className="card">
        <h2>Shopping activity</h2>
        <Empty text="No request yet. Start one in the Assistant." />
        <button type="button" className="primary" onClick={onAssistant}>
          Open Assistant
        </button>
      </section>
    );
  }

  const { session, selected, checkoutId, status } = current;
  const sourceLabel = interpretationLabel(session);
  return (
    <>
      <section className="activity">
        <div className="card request-card">
          <div className="row">
            <h2>Current request</h2>
            <StatusChip status={status} />
          </div>
          <blockquote>“{session.query}”</blockquote>
          {sourceLabel && <small className="helper">{sourceLabel}</small>}
          <dl>
            <div>
              <dt>Understood as</dt>
              <dd>{session.understood.keywords.join(", ") || "—"}</dd>
            </div>
            <div>
              <dt>Price limit</dt>
              <dd>{money(session.understood.max_price)}</dd>
            </div>
            <div>
              <dt>Quantity</dt>
              <dd>{session.understood.quantity}</dd>
            </div>
            <div>
              <dt>Budget</dt>
              <dd>{money(session.budget)}</dd>
            </div>
            <div>
              <dt>Selected item</dt>
              <dd>{selected ? selected.name : "—"}</dd>
            </div>
            <div>
              <dt>Payment approval</dt>
              <dd>You, in the Secure Wallet</dd>
            </div>
          </dl>
          <div className="trace">
            Session {session.id}
            <br />
            Trace {session.trace_id}
            {checkoutId && (
              <>
                <br />
                Checkout {checkoutId}
              </>
            )}
          </div>
        </div>
        <div className="card">
          <div className="row">
            <h2>Agent activity</h2>
            <button type="button" className="secondary icon-button" onClick={onRefresh}>
              <RefreshCw size={15} aria-hidden="true" />
              Refresh
            </button>
          </div>
          <p className="helper">
            {live
              ? "Updates every few seconds while a decision is pending."
              : "Every step the agent recorded for this request."}
          </p>
          <Outcome record={current} progress={progress} onWallet={onWallet} />
          {progress.length ? (
            <ol className="steps" aria-label="Agent activity">
              {progress.map((row, index) => {
                const Icon = stepIcons[row.step as keyof typeof stepIcons] ?? MessageSquare;
                return (
                  <li key={`${row.created_at}-${index}`} className={`step ${row.step}`}>
                    <span aria-hidden="true">
                      <Icon size={16} strokeWidth={1.8} />
                    </span>
                    <div>
                      <strong>{stepLabel(row.step)}</strong>
                      <p>{row.message}</p>
                    </div>
                    <time dateTime={row.created_at}>{time(row.created_at)}</time>
                  </li>
                );
              })}
            </ol>
          ) : (
            <Empty text="No steps recorded yet." />
          )}
        </div>
      </section>
      <section className="card past">
        <div className="row">
          <h2>Past requests</h2>
          <span className="helper">{requests.length} in this browser session</span>
        </div>
        <div className="table-wrap" tabIndex={0} role="region" aria-label="Past requests">
          <table>
            <thead>
              <tr>
                <th>When</th>
                <th>Request</th>
                <th>Budget</th>
                <th>Selected item</th>
                <th>Status</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {requests.map((row) => (
                <tr key={row.session.id} className={row.session.id === session.id ? "current" : ""}>
                  <td>{time(row.createdAt)}</td>
                  <td>{row.session.query}</td>
                  <td>{money(row.session.budget)}</td>
                  <td>
                    {row.selected
                      ? `${row.selected.name} · ${money(lineTotal(row.selected, row.session.understood.quantity))}`
                      : "—"}
                  </td>
                  <td>
                    <StatusChip status={row.status} />
                  </td>
                  <td>
                    {row.session.id === session.id ? (
                      <span className="helper">Showing</span>
                    ) : (
                      <button type="button" className="link" onClick={() => onOpen(row.session.id)}>
                        View
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </>
  );
}
