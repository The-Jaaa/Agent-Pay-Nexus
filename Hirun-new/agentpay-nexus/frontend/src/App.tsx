import { ReactNode, useEffect, useState } from "react";
import {
  ArrowRight, ChevronRight, FileSignature, GitBranch, HeartPulse, History, Landmark, LogOut, MessageSquareText,
  ReceiptText, Settings2, ShieldCheck, ShoppingBag, Store, UserRound, Wallet, Boxes, ScrollText,
} from "lucide-react";
import { auth, Checkout, MANAGED_AUTH, useApi } from "./api";
import { NavContext, PageId } from "./nav";
import { AppProvider, ThemeToggle, useApp } from "./ui";
import { Activity, Assistant } from "./pages/Shopper";
import { Mandates, WalletReview } from "./pages/Wallet";
import { Operations, Storefront } from "./pages/Merchant";
import { BankAccount, Ledger } from "./pages/Bank";
import { Admin, HealthPage, Trace } from "./pages/Audit";

type RoleId = "shopper" | "wallet" | "merchant" | "bank" | "auditor" | "admin";
const ROLES: { id: RoleId; name: string; text: string; home: PageId; icon: ReactNode; initials: string }[] = [
  { id: "shopper", name: "Shopper", text: "Ask the agent to find products and prepare a checkout.", home: "assistant", icon: <ShoppingBag size={19} />, initials: "SH" },
  { id: "wallet", name: "Wallet owner", text: "Same shopper, reviewing and approving the exact purchase terms.", home: "wallet-review", icon: <Wallet size={19} />, initials: "WO" },
  { id: "merchant", name: "Merchant operator", text: "Manage the catalogue, checkouts and completed orders.", home: "storefront", icon: <Store size={19} />, initials: "MO" },
  { id: "bank", name: "Mock bank operator", text: "Inspect payment decisions, receipts and the ledger.", home: "bank-account", icon: <Landmark size={19} />, initials: "BO" },
  { id: "auditor", name: "System auditor", text: "Read-only traces, rejections and service health.", home: "trace", icon: <ShieldCheck size={19} />, initials: "AU" },
  { id: "admin", name: "Demo administrator", text: "Reset data and load test scenarios.", home: "admin", icon: <Settings2 size={19} />, initials: "AD" },
];

const NAV: { group: string; items: { id: PageId; label: string; icon: ReactNode }[] }[] = [
  { group: "Shopping Agent", items: [{ id: "assistant", label: "Assistant", icon: <MessageSquareText size={17} /> }, { id: "activity", label: "Activity", icon: <History size={17} /> }] },
  { group: "Secure Wallet", items: [{ id: "wallet-review", label: "Review & approve", icon: <ShieldCheck size={17} /> }, { id: "mandates", label: "Mandate vault", icon: <FileSignature size={17} /> }] },
  { group: "Merchant", items: [{ id: "storefront", label: "Storefront", icon: <Store size={17} /> }, { id: "operations", label: "Inventory & orders", icon: <Boxes size={17} /> }] },
  { group: "Mock Bank", items: [{ id: "bank-account", label: "Account & receipts", icon: <ReceiptText size={17} /> }, { id: "ledger", label: "Authorization & ledger", icon: <ScrollText size={17} /> }] },
  { group: "Audit", items: [{ id: "trace", label: "Transaction trace", icon: <GitBranch size={17} /> }, { id: "health", label: "Health & rejections", icon: <HeartPulse size={17} /> }] },
  { group: "Administration", items: [{ id: "admin", label: "Demo controls", icon: <Settings2 size={17} /> }] },
];

const PAGES: Record<PageId, () => ReactNode> = {
  assistant: Assistant, activity: Activity, "wallet-review": WalletReview, mandates: Mandates, storefront: Storefront, operations: Operations,
  "bank-account": BankAccount, ledger: Ledger, trace: Trace, health: HealthPage, admin: Admin,
};

function IdentityScreen({ onChoose }: { onChoose: (role: RoleId) => void }) {
  return (
    <div className="identity-page">
      <header>
        <div className="brand"><div className="brand-mark">A</div><div><strong>AgentPay Nexus</strong><small>Simulated AP2 reference flow</small></div></div>
        <div className="row"><span className="env-pill"><i />Mock data only</span><ThemeToggle /></div>
      </header>
      <h1 style={{ fontSize: 34, letterSpacing: "-0.02em", fontWeight: 650 }}>Choose a demo identity</h1>
      <p className="muted" style={{ margin: "10px 0 32px", maxWidth: 640 }}>Each identity opens the workspace for that participant. You can switch at any time; no passwords or real payment details are used.</p>
      <div className="identity-grid">
        <div className="card card-pad stack">
          <div className="eyebrow">Why identity matters</div>
          <p style={{ fontSize: 19, fontWeight: 600, lineHeight: 1.4 }}>An agent can help you shop, but only the right participant can approve and pay.</p>
          <p className="muted">The Shopping Agent finds products and prepares a checkout. Only the Wallet owner can sign the payment. The bank and merchant each verify that signature independently, and the audit log records every step.</p>
          <div className="callout" style={{ marginTop: "auto" }}>This is a role simulation for the demo. A production system would use OIDC sign-in and enforce roles on every API.</div>
        </div>
        <div className="role-grid">
          {ROLES.map((r) => (
            <button key={r.id} className="card role" onClick={() => onChoose(r.id)}>
              <div className="role-icon">{r.icon}</div>
              <h3>{r.name}</h3>
              <p>{r.text}</p>
              <span className="go">Continue <ArrowRight size={15} /></span>
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}

function Shell({ role, onSwitch, user }: { role: RoleId; onSwitch: () => void; user?: string }) {
  const identity = ROLES.find((r) => r.id === role)!;
  const [page, setPage] = useState<PageId>(() => (localStorage.getItem("agentpay.page") as PageId) || identity.home);
  const { technical, setTechnical } = useApp();
  const reviews = useApi<Checkout[]>("/wallet/reviews", { interval: 5000 });
  const pending = (reviews.data ?? []).filter((c) => c.status === "pending_approval").length;
  const go = (next: PageId) => { setPage(next); localStorage.setItem("agentpay.page", next); window.scrollTo({ top: 0 }); };
  const group = NAV.find((g) => g.items.some((i) => i.id === page));
  const item = group?.items.find((i) => i.id === page);
  const Page = PAGES[page] ?? Assistant;

  return (
    <NavContext.Provider value={{ page, go }}>
      <div className="shell">
        <a className="skip-link" href="#content" onClick={(e) => { e.preventDefault(); document.getElementById("content")?.focus(); }}>Skip to main content</a>
        <aside className="sidebar" aria-label="Sidebar">
          <div className="brand"><div className="brand-mark">A</div><div><strong>AgentPay Nexus</strong><small>AP2 reference demo</small></div></div>
          <nav className="nav" aria-label="Workspaces">
            {NAV.map((g) => (
              <div key={g.group} className="nav-group">
                <span>{g.group}</span>
                {g.items.map((i) => (
                  <button key={i.id} className={`nav-item ${page === i.id ? "active" : ""}`} aria-current={page === i.id ? "page" : undefined} onClick={() => go(i.id)}>
                    {i.icon}{i.label}{i.id === "wallet-review" && pending > 0 && <span className="count" aria-label={`${pending} pending`}>{pending}</span>}
                  </button>
                ))}
              </div>
            ))}
          </nav>
          <div className="identity-card">
            <div className="avatar">{identity.initials}</div>
            <div className="who"><strong>{identity.name}</strong><small>{user ? user : "Demo identity"}</small></div>
            <button className="btn ghost sm" onClick={onSwitch} aria-label="Switch identity" title="Switch identity"><LogOut /></button>
          </div>
          {MANAGED_AUTH && <button className="btn ghost sm block" onClick={auth.logout}>Sign out of Choreo</button>}
        </aside>
        <div className="main">
          <header className="topbar">
            <div className="crumbs">{group?.group}<ChevronRight size={14} /><strong>{item?.label}</strong></div>
            <div className="spacer" />
            <button className={`toggle ${technical ? "on" : ""}`} onClick={() => setTechnical(!technical)} aria-pressed={technical}><span className="track" />Technical details</button>
            <span className="env-pill"><i />Local demo · mock data</span>
            <span className="env-pill"><UserRound size={13} />{identity.name}</span>
            <ThemeToggle />
          </header>
          <main className="content" id="content" tabIndex={-1}><Page /></main>
        </div>
      </div>
    </NavContext.Provider>
  );
}

/** Shown only when the Choreo web app has managed authentication enabled and no session exists. */
function SignInScreen() {
  return (
    <div className="identity-page" style={{ justifyContent: "center", alignItems: "center", textAlign: "center" }}>
      <div className="card card-pad stack" style={{ maxWidth: 440, alignItems: "center", padding: 36 }}>
        <div className="brand-mark" style={{ width: 44, height: 44, fontSize: 20 }}>A</div>
        <h1 style={{ fontSize: 24 }}>Sign in to AgentPay Nexus</h1>
        <p className="muted">This deployment is protected by managed sign-in. After signing in you can choose a demo identity.</p>
        <button className="btn primary lg block" onClick={auth.login}>Sign in</button>
        <p className="subtle" style={{ fontSize: 12.5 }}>Mock data only. No real payments.</p>
      </div>
    </div>
  );
}

export default function App() {
  const [role, setRole] = useState<RoleId | null>(() => localStorage.getItem("agentpay.identity") as RoleId | null);
  const [session, setSession] = useState<"checking" | "none" | string>(MANAGED_AUTH ? "checking" : "local");
  useEffect(() => { document.title = "AgentPay Nexus"; }, []);
  useEffect(() => {
    if (!MANAGED_AUTH) return;
    auth.userinfo().then((info) => setSession(info ? info.email || info.name || info.sub || "Signed in" : "none")).catch(() => setSession("none"));
  }, []);
  const choose = (id: RoleId) => {
    localStorage.setItem("agentpay.identity", id);
    localStorage.setItem("agentpay.page", ROLES.find((r) => r.id === id)!.home);
    setRole(id);
  };
  const leave = () => { localStorage.removeItem("agentpay.identity"); setRole(null); };
  const user = session === "local" || session === "checking" || session === "none" ? undefined : session;
  return (
    <AppProvider>
      {session === "checking" ? <div className="identity-page" style={{ justifyContent: "center", alignItems: "center" }}><span className="muted">Checking your session…</span></div>
        : session === "none" ? <SignInScreen />
        : role ? <Shell key={role} role={role} onSwitch={leave} user={user} /> : <IdentityScreen onChoose={choose} />}
    </AppProvider>
  );
}

