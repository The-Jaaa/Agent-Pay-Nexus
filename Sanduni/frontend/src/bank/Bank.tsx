import { useEffect, useState } from "react";
import { api } from "../api";
import type { Payment } from "../api";
import { Empty, ErrorBox, Metric, money, Status } from "../components";

type Account = { balance: string; limit: string; daily_limit: string };
type Debit = { id: string; transaction_id: string; amount: string; balance_after: string };

export function Bank({ inspector }: { inspector: boolean }) {
  const [account, setAccount] = useState<Account>();
  const [payments, setPayments] = useState<Payment[]>([]);
  const [ledger, setLedger] = useState<Debit[]>([]);
  const [error, setError] = useState("");
  useEffect(() => {
    Promise.all([api<Account[]>("/bank/accounts"), api<Payment[]>("/bank/transactions"),
      api<Debit[]>("/bank/ledger")]).then(([accounts, transactions, debits]) => {
      setAccount(accounts[0]);
      setPayments(transactions);
      setLedger(debits);
    }).catch(cause => setError(cause.message));
  }, []);

  return <>
    <ErrorBox error={error} />
    <div className="metric-row">
      <Metric label="Available balance" value={account ? money(account.balance) : "—"} />
      <Metric label="Payment limit" value={account ? money(account.limit) : "—"} />
      <Metric label="Daily limit" value={account ? money(account.daily_limit) : "—"} />
    </div>
    <div className="two-col">
      <section>
        <h2>Transactions and receipts</h2>
        {payments.map(row => <article className="card compact" key={row.id}>
          <div className="row"><strong>{money(row.amount)}</strong><Status value={row.outcome} /></div>
          <p>{row.receipt_reference ?? row.reason?.replaceAll("_", " ")}</p>
          {inspector && <p>{row.id} · {row.checkout_id}</p>}
        </article>)}
        {!payments.length && <Empty text="No payment decision has been recorded." />}
      </section>
      <section>
        <h2>Ledger debits</h2>
        {ledger.map(row => <article className="card compact" key={row.id}>
          <strong>{money(row.amount)}</strong><p>Balance after debit: {money(row.balance_after)}</p>
          {inspector && <p>{row.transaction_id}</p>}
        </article>)}
        {!ledger.length && <Empty text="No account debits have been recorded." />}
      </section>
    </div>
  </>;
}
