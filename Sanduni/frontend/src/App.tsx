import { useEffect, useRef, useState } from "react";
import { Shopper } from "./shopper/Shopper";
import { Wallet } from "./wallet/Wallet";
import { Merchant } from "./merchant/Merchant";
import { Bank } from "./bank/Bank";
import { Audit } from "./audit/Audit";
import { Logo } from "./components/Logo";
import { Moon, Sun } from "lucide-react";
import { THEME_STORAGE_KEY, WORKSPACES } from "./constants";

type Workspace = (typeof WORKSPACES)[number];
type Theme = "dark" | "light";

function savedTheme(): Theme {
  try {
    return localStorage.getItem(THEME_STORAGE_KEY) === "light" ? "light" : "dark";
  } catch {
    return "dark";
  }
}

/** Render the shared workspace navigation, theme controls, and selected module. */
export default function App() {
  const [workspace, setWorkspace] = useState<Workspace>("Shopper");
  const [inspector, setInspector] = useState(false);
  const [theme, setTheme] = useState<Theme>(savedTheme);
  const [checkoutId, setCheckoutId] = useState<string>();
  const navRef = useRef<HTMLElement>(null);
  useEffect(() => {
    const behavior = window.matchMedia?.("(prefers-reduced-motion: reduce)")?.matches ? "auto" : "smooth";
    const scrollActive = (behavior: ScrollBehavior) =>
      navRef.current
        ?.querySelector("button.active")
        ?.scrollIntoView?.({ block: "nearest", inline: "nearest", behavior });
    const onResize = () => scrollActive("auto");
    scrollActive(behavior);
    window.addEventListener("resize", onResize);
    return () => window.removeEventListener("resize", onResize);
  }, [workspace]);
  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    try {
      localStorage.setItem(THEME_STORAGE_KEY, theme);
    } catch {
      /* Storage may be disabled. */
    }
  }, [theme]);
  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">
          <Logo />
          <span className="wordmark">
            <strong>AgentPay</strong> Nexus
          </span>
        </div>
        <nav ref={navRef} aria-label="Demo workspace switcher">
          {WORKSPACES.map((tab) => (
            <button
              key={tab}
              aria-pressed={workspace === tab}
              className={workspace === tab ? "active" : ""}
              onClick={() => {
                setCheckoutId(undefined);
                setWorkspace(tab);
              }}
            >
              {tab}
            </button>
          ))}
        </nav>
        <button className={`inspector ${inspector ? "on" : ""}`} onClick={() => setInspector(!inspector)}>
          Inspector {inspector ? "On" : "Off"}
        </button>
        <button
          type="button"
          className="theme-toggle"
          aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} theme`}
          onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
        >
          {theme === "dark" ? <Sun aria-hidden="true" /> : <Moon aria-hidden="true" />}
        </button>
      </header>
      <main>
        <div className="page-heading">
          <div>
            <h1>{workspace}</h1>
            {inspector && <p className="helper">Simulated AP2 reference flow</p>}
          </div>
        </div>
        {workspace === "Shopper" && (
          <Shopper
            inspector={inspector}
            onWallet={(id) => {
              setCheckoutId(id);
              setWorkspace("Secure Wallet");
            }}
          />
        )}
        {workspace === "Secure Wallet" && <Wallet inspector={inspector} checkoutId={checkoutId} />}
        {workspace === "Merchant" && <Merchant inspector={inspector} />}
        {workspace === "Mock Bank" && <Bank inspector={inspector} />}
        {workspace === "Audit Console" && <Audit inspector={inspector} />}
      </main>
    </div>
  );
}
