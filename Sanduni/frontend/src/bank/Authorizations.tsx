/** Payment checks, authorization history, and account ledger. */
import { CHECK_STATE, PAYMENT_OUTCOME } from "./constants";
import { Empty, money } from "../components";
import { CHECKS, checkStates, Chip, outcome, short } from "./model";
import type { Account, Debit, Decision } from "./model";
import { Check, Minus, X } from "lucide-react";

type Props = { account?: Account; decisions: Decision[]; ledger: Debit[]; inspector: boolean };

const CHECK_ICONS = { [CHECK_STATE.PASSED]: Check, [CHECK_STATE.FAILED]: X, [CHECK_STATE.SKIPPED]: Minus };

/** Display the latest rule checks, decision history, and ledger entries. */
export function Authorizations({ account, decisions, ledger, inspector }: Props) {
  const latest = decisions[0];
  const states = latest ? checkStates(latest) : [];

  return (
    <>
      <div className="bank-split">
        <section className="card">
          {latest ? (
            <>
              <div className="row">
                <div>
                  <h2>Latest authorization</h2>
                  <p className="helper">
                    {money(latest.amount)} · checkout {short(latest.checkout_id)}
                  </p>
                </div>
                <Chip {...outcome(latest)} />
              </div>
              <ul className="bank-checks" aria-label="Authorization checks">
                {CHECKS.map((check, index) => {
                  const state = states[index];
                  const Icon = CHECK_ICONS[state];
                  return (
                    <li key={check.label} className={state}>
                      <span aria-hidden="true">
                        <Icon size={14} />
                      </span>
                      <strong>
                        <span>{check.label}</span>
                        <span className="bank-check-status">
                          {state === CHECK_STATE.PASSED
                            ? "Passed"
                            : state === CHECK_STATE.FAILED
                              ? "Failed"
                              : "Not checked"}
                        </span>
                      </strong>
                      <code>
                        {state === CHECK_STATE.SKIPPED ? "not checked" : (check.value?.(account) ?? "")}
                      </code>
                    </li>
                  );
                })}
              </ul>
              {inspector && (
                <p className="helper">
                  Invalid or expired evidence is rejected before the account checks run, and a declined
                  payment never creates a debit.
                </p>
              )}
            </>
          ) : (
            <>
              <h2>Latest authorization</h2>
              <Empty text="No payment has been submitted by the Wallet yet." />
            </>
          )}
        </section>
        <section className="card">
          <h2>Replay protection</h2>
          {inspector && (
            <p className="helper">
              Each payment request carries an idempotency key. The same key with the same request returns the
              original result; the same key with a different request is rejected. Neither creates a second
              debit.
            </p>
          )}
          <div className="bank-counts">
            <div>
              <span>Decisions</span>
              <strong>{decisions.length}</strong>
            </div>
            <div>
              <span>Ledger debits</span>
              <strong>{ledger.length}</strong>
            </div>
            <div>
              <span>Approved</span>
              <strong>{decisions.filter((row) => row.outcome === PAYMENT_OUTCOME.APPROVED).length}</strong>
            </div>
          </div>
        </section>
      </div>
      <section className="card bank-table">
        <h2>Payment decisions</h2>
        {decisions.length ? (
          <div className="table-wrap" tabIndex={0} role="region" aria-label="Payment decisions">
            <table>
              <thead>
                <tr>
                  <th>Transaction</th>
                  <th>Idempotency key</th>
                  <th>Checkout</th>
                  <th>Amount</th>
                  <th>Outcome</th>
                  <th>Receipt</th>
                </tr>
              </thead>
              <tbody>
                {decisions.map((row) => (
                  <tr key={row.id}>
                    <td>
                      <code>{short(row.id)}</code>
                    </td>
                    <td>
                      <code className="bank-key" title={row.idempotency_key}>
                        {row.idempotency_key ?? "—"}
                      </code>
                    </td>
                    <td>
                      <code>{short(row.checkout_id)}</code>
                    </td>
                    <td>{money(row.amount)}</td>
                    <td>
                      <Chip {...outcome(row)} />
                    </td>
                    <td>{row.receipt_reference ?? "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <Empty text="No payment decision has been recorded." />
        )}
      </section>
      <section className="card bank-table">
        <h2>Ledger</h2>
        {inspector && <p className="helper">Append-only · one debit per approved payment</p>}
        {ledger.length ? (
          <div className="table-wrap" tabIndex={0} role="region" aria-label="Ledger">
            <table>
              <thead>
                <tr>
                  <th>Entry</th>
                  <th>Time</th>
                  <th>Transaction</th>
                  <th>Debit</th>
                  <th>Balance after</th>
                </tr>
              </thead>
              <tbody>
                {ledger.map((row) => (
                  <tr key={row.id}>
                    <td>
                      <code>{short(row.id)}</code>
                    </td>
                    <td>{row.created_at ? new Date(row.created_at).toLocaleTimeString() : "—"}</td>
                    <td>
                      <code>{inspector ? row.transaction_id : short(row.transaction_id)}</code>
                    </td>
                    <td className="bank-debit">−{money(row.amount)}</td>
                    <td>{money(row.balance_after)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <Empty text="No account debits have been recorded." />
        )}
      </section>
    </>
  );
}
