/** Account balances, receipt, and recent payment decisions. */
import { DEFAULT_CURRENCY } from "../constants";
import { ACCOUNT_STATUS, PAYMENT_OUTCOME, FULL_PERCENT, MIN_METER_MAX } from "./constants";
import { Empty, money } from "../components";
import { Chip, outcome, short, spentToday } from "./model";
import type { Account, Debit, Decision } from "./model";
import { ArrowUpRight, Check, Wallet, XCircle } from "lucide-react";

type Props = { account?: Account; decisions: Decision[]; ledger: Debit[]; inspector: boolean };

/** Render account limits, the latest receipt, and recent Bank decisions. */
export function AccountView({ account, decisions, ledger, inspector }: Props) {
  const spent = spentToday(ledger);
  const dailyLimit = Number(account?.daily_limit ?? 0);
  const percentUsed = dailyLimit ? Math.min(FULL_PERCENT, (spent / dailyLimit) * FULL_PERCENT) : 0;
  const receipt = decisions.find((row) => row.outcome === PAYMENT_OUTCOME.APPROVED);
  const debit = receipt && ledger.find((row) => row.transaction_id === receipt.id);
  const active = (account?.status ?? ACCOUNT_STATUS.ACTIVE) === ACCOUNT_STATUS.ACTIVE;

  return (
    <>
      <div className="bank-metrics">
        <div className="card bank-balance">
          <span className="inline-icon">
            <Wallet size={18} aria-hidden="true" />
            Available balance
          </span>
          <strong>
            {account ? money(account.balance) : "—"} <small>{account?.currency ?? DEFAULT_CURRENCY}</small>
          </strong>
          <small>Account {account?.masked_number ?? "—"}</small>
        </div>
        <div className="card">
          <span>Daily spending</span>
          <strong>
            {money(spent)} <small>of {account ? money(account.daily_limit) : "—"}</small>
          </strong>
          <div
            className="bank-meter"
            role="meter"
            aria-label="Daily spending"
            aria-valuemin={0}
            aria-valuemax={Math.max(MIN_METER_MAX, dailyLimit)}
            aria-valuenow={Math.min(spent, dailyLimit)}
            aria-valuetext={`${money(spent)} of ${money(dailyLimit)}`}
          >
            <span style={{ width: `${percentUsed}%` }} />
          </div>
          <small>
            {account
              ? `${money(Math.max(0, dailyLimit - spent))} left today · per payment max ${money(account.limit)}`
              : ""}
          </small>
        </div>
        <div className="card">
          <span>Account status</span>
          <strong className={active ? "bank-good" : "bank-bad"}>{active ? "Active" : "Inactive"}</strong>
          <small>Overdraft disabled for demo accounts</small>
        </div>
      </div>
      <div className="bank-split">
        <section className="card">
          {receipt ? (
            <>
              <div className="row">
                <h2>Receipt {receipt.receipt_reference}</h2>
                <Chip label="Approved" tone="ok" />
              </div>
              <dl className="bank-receipt">
                <div>
                  <dt>Amount</dt>
                  <dd className="bank-amount">
                    {money(receipt.amount)} <small>{receipt.currency ?? DEFAULT_CURRENCY}</small>
                  </dd>
                </div>
                <div>
                  <dt>Checkout</dt>
                  <dd>
                    <code>{short(receipt.checkout_id)}</code>
                  </dd>
                </div>
                <div>
                  <dt>Paid from</dt>
                  <dd>Demo account {account?.masked_number ?? ""}</dd>
                </div>
                <div>
                  <dt>Reference</dt>
                  <dd>{receipt.receipt_reference}</dd>
                </div>
                <div>
                  <dt>Transaction</dt>
                  <dd>
                    <code>{short(receipt.id)}</code>
                  </dd>
                </div>
                <div>
                  <dt>Balance after</dt>
                  <dd>{debit ? money(debit.balance_after) : "—"}</dd>
                </div>
              </dl>
              <p className="bank-note ok">
                <Check size={16} aria-hidden="true" /> Result returned to the Wallet, which forwarded it to
                the merchant.
              </p>
              {inspector && (
                <div className="inspector-data">
                  <span>Transaction: {receipt.id}</span>
                  <span>Checkout: {receipt.checkout_id}</span>
                  <span>Idempotency key: {receipt.idempotency_key ?? "—"}</span>
                </div>
              )}
            </>
          ) : (
            <>
              <h2>Latest receipt</h2>
              <Empty text="No payment has been approved yet." />
            </>
          )}
        </section>
        <section className="card">
          <h2>Recent payment decisions</h2>
          {inspector && <p className="helper">Every decision is deterministic and recorded once</p>}
          {decisions.length ? (
            <ul className="bank-decisions" aria-label="Recent payment decisions">
              {decisions.map((row) => {
                const state = outcome(row);
                return (
                  <li key={row.id} className={state.tone}>
                    <div className="row">
                      <strong className="bank-decision-amount">
                        {row.outcome === PAYMENT_OUTCOME.APPROVED ? (
                          <ArrowUpRight aria-hidden="true" size={17} />
                        ) : (
                          <XCircle aria-hidden="true" size={17} />
                        )}
                        {money(row.amount)} · checkout <code>{short(row.checkout_id)}</code>
                      </strong>
                      <Chip {...state} />
                    </div>
                    <div className="row">
                      <span>
                        Transaction <code>{short(row.id)}</code>
                      </span>
                      <span>
                        {row.outcome === PAYMENT_OUTCOME.APPROVED
                          ? `Ledger debit · ${row.receipt_reference}`
                          : "No debit"}
                      </span>
                    </div>
                  </li>
                );
              })}
            </ul>
          ) : (
            <Empty text="No payment decision has been recorded." />
          )}
        </section>
      </div>
    </>
  );
}
