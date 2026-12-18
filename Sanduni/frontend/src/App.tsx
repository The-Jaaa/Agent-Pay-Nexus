import { useState } from "react";
import { Shopper } from "./shopper/Shopper";
import { Wallet } from "./wallet/Wallet";
import { Merchant } from "./merchant/Merchant";
import { Bank } from "./bank/Bank";
import { Audit } from "./audit/Audit";

type Workspace = "Shopper" | "Secure Wallet" | "Merchant" | "Mock Bank" | "Audit Console";
const tabs: Workspace[] = ["Shopper", "Secure Wallet", "Merchant", "Mock Bank", "Audit Console"];

export default function App() {
  const [workspace, setWorkspace] = useState<Workspace>("Shopper");
  const [inspector, setInspector] = useState(false);
  const [checkoutId, setCheckoutId] = useState<string>();
  return <div className="app-shell">
    <header className="topbar">
      <div className="brand"><span className="brand-mark">AP</span><div><strong>AgentPay Nexus</strong><small>Simulated AP2 reference flow</small></div></div>
      <nav aria-label="Demo workspace switcher">{tabs.map(tab => <button key={tab} className={workspace === tab ? "active" : ""} onClick={() => {
        setCheckoutId(undefined);
        setWorkspace(tab);
      }}>{tab}</button>)}</nav>
      <button className={`inspector ${inspector ? "on" : ""}`} onClick={() => setInspector(!inspector)}>Inspector {inspector ? "On" : "Off"}</button>
    </header>
    <main>
      <div className="page-heading"><div><p className="eyebrow">AUTHORIZED DEMO WORKSPACE</p><h1>{workspace}</h1></div><span className="environment">LOCAL MVP</span></div>
      {workspace === "Shopper" && <Shopper onWallet={id => {
        setCheckoutId(id);
        setWorkspace("Secure Wallet");
      }} />}
      {workspace === "Secure Wallet" && <Wallet inspector={inspector} checkoutId={checkoutId} />}
      {workspace === "Merchant" && <Merchant />}
      {workspace === "Mock Bank" && <Bank inspector={inspector} />}
      {workspace === "Audit Console" && <Audit />}
    </main>
  </div>;
}
