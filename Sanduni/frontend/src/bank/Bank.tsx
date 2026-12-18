import { useCallback, useEffect, useState } from "react";
import { api } from "../api";
import { ErrorBox, Skeleton } from "../components";
import { AccountView } from "./AccountView";
import { Authorizations } from "./Authorizations";
import type { Account, Debit, Decision } from "./model";
import "./bank.css";

type View = "Account & receipts" | "Authorization & ledger";

export function Bank({ inspector }: { inspector: boolean }) {
  const [view, setView] = useState<View>("Account & receipts");
  const [account, setAccount] = useState<Account>();
  const [decisions, setDecisions] = useState<Decision[]>([]);
  const [ledger, setLedger] = useState<Debit[]>([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  const load = useCallback(async () => {
    const [accounts, transactions, debits] = await Promise.all([
      api<Account[]>("/bank/accounts"), api<Decision[]>("/bank/transactions"), api<Debit[]>("/bank/ledger"),
    ]);
    setAccount(accounts[0]);
    setDecisions(transactions);
    setLedger(debits);
  }, []);
  useEffect(() => { load().catch(cause => setError(cause.message)).finally(() => setLoading(false)); }, [load]);

  return <div className="bank-module">
    <nav className="bank-views" aria-label="Mock Bank views">
      {(["Account & receipts", "Authorization & ledger"] as View[]).map(name => <button key={name} type="button"
        className={view === name ? "active" : ""} aria-pressed={view === name} onClick={() => setView(name)}>{name}</button>)}
    </nav>
    <ErrorBox error={error} />
    {loading && <Skeleton />}
    <div hidden={loading} aria-busy={loading}>{view === "Account & receipts"
      ? <AccountView account={account} decisions={decisions} ledger={ledger} inspector={inspector} />
      : <Authorizations account={account} decisions={decisions} ledger={ledger} inspector={inspector} />}</div>
  </div>;
}
