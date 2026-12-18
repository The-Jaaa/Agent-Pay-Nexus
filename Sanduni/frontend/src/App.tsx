import { useEffect, useState } from "react";
import { Shopper } from "./shopper/Shopper";
import { Wallet } from "./wallet/Wallet";
import { Merchant } from "./merchant/Merchant";
import { Bank } from "./bank/Bank";
import { Audit } from "./audit/Audit";
import { Logo } from "./components/Logo";

type Workspace = "Shopper" | "Secure Wallet" | "Merchant" | "Mock Bank" | "Audit Console";
const tabs: Workspace[] = ["Shopper", "Secure Wallet", "Merchant", "Mock Bank", "Audit Console"];
type Theme = "dark" | "light";

function savedTheme(): Theme {
  try {
    return localStorage.getItem("agentpay.theme") === "light" ? "light" : "dark";
  } catch {
    return "dark";
  }
}

export default function App() {
  const [workspace, setWorkspace] = useState<Workspace>("Shopper");
  const [inspector, setInspector] = useState(false);
  const [theme, setTheme] = useState<Theme>(savedTheme);
  const [checkoutId, setCheckoutId] = useState<string>();
  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    try { localStorage.setItem("agentpay.theme", theme); } catch { /* Storage may be disabled. */ }
  }, [theme]);
  return <div className="app-shell">
    <header className="topbar">
      <div className="brand"><Logo /><span className="wordmark"><strong>AgentPay</strong> Nexus</span></div>
      <nav aria-label="Demo workspace switcher">{tabs.map(tab => <button key={tab} aria-pressed={workspace === tab} className={workspace === tab ? "active" : ""} onClick={() => {
        setCheckoutId(undefined);
        setWorkspace(tab);
      }}>{tab}</button>)}</nav>
      <button className={`inspector ${inspector ? "on" : ""}`} onClick={() => setInspector(!inspector)}>Inspector {inspector ? "On" : "Off"}</button>
      <button type="button" className="theme-toggle" aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} theme`}
        onClick={() => setTheme(theme === "dark" ? "light" : "dark")}>
        {theme === "dark"
          ? <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round"><circle cx="12" cy="12" r="4" /><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5" /></svg>
          : <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round"><path d="M20.8 14.2A9 9 0 0 1 9.8 3.2a9 9 0 1 0 11 11Z" /></svg>}
      </button>
    </header>
    <main>
      <div className="page-heading"><div><h1>{workspace}</h1>{inspector && <p className="helper">Simulated AP2 reference flow</p>}</div></div>
      {workspace === "Shopper" && <Shopper inspector={inspector} onWallet={id => {
        setCheckoutId(id);
        setWorkspace("Secure Wallet");
      }} />}
      {workspace === "Secure Wallet" && <Wallet inspector={inspector} checkoutId={checkoutId} />}
      {workspace === "Merchant" && <Merchant inspector={inspector} />}
      {workspace === "Mock Bank" && <Bank inspector={inspector} />}
      {workspace === "Audit Console" && <Audit inspector={inspector} />}
    </main>
  </div>;
}
