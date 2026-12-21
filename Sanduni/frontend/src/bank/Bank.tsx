/** Mock Bank workspace and read-only data loading. */
import { useEffect, useState } from "react";
import { api } from "../api";
import { ErrorBox, Skeleton } from "../components";
import { AccountView } from "./AccountView";
import { Authorizations } from "./Authorizations";
import { BANK_VIEWS } from "./constants";
import type { Account, Debit, Decision } from "./model";
import "./bank.css";

type View = (typeof BANK_VIEWS)[number];

/** Load the Bank data and show the selected view or a request error. */
export function Bank({ inspector }: { inspector: boolean }) {
  const [view, setView] = useState<View>(BANK_VIEWS[0]);
  const [account, setAccount] = useState<Account>();
  const [decisions, setDecisions] = useState<Decision[]>([]);
  const [ledger, setLedger] = useState<Debit[]>([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    void Promise.all([
      api<Account[]>("/bank/accounts"),
      api<Decision[]>("/bank/transactions"),
      api<Debit[]>("/bank/ledger"),
    ])
      .then(([accounts, transactions, debits]) => {
        setAccount(accounts[0]);
        setDecisions(transactions);
        setLedger(debits);
      })
      .catch((cause: unknown) => {
        setError(cause instanceof Error && cause.message ? cause.message : "Could not load Mock Bank data.");
      })
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="bank-module">
      <nav className="bank-views" aria-label="Mock Bank views">
        {BANK_VIEWS.map((name) => (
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
      {loading && <Skeleton />}
      <div hidden={loading} aria-busy={loading}>
        {view === BANK_VIEWS[0] ? (
          <AccountView account={account} decisions={decisions} ledger={ledger} inspector={inspector} />
        ) : (
          <Authorizations account={account} decisions={decisions} ledger={ledger} inspector={inspector} />
        )}
      </div>
    </div>
  );
}
