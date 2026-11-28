import { createContext, ReactNode, useCallback, useContext, useEffect, useState } from "react";
import { CircleAlert, CircleCheck, CircleDashed, CircleX, Info, LoaderCircle, Moon, Sun } from "lucide-react";
import { productImage } from "./api";

/* ---------------- Status vocabulary ----------------
   Backend status strings mapped once to a tone and a readable label. */
type Tone = "ok" | "warn" | "bad" | "info" | "accent" | "neutral";
const STATUS: Record<string, [Tone, string]> = {
  success: ["ok", "Success"], approved: ["ok", "Approved"], completed: ["ok", "Completed"], healthy: ["ok", "Healthy"],
  active: ["ok", "Active"], user_authorized: ["info", "User-signed"], merchant_verified: ["ok", "Merchant verified"],
  mandate_verified: ["ok", "Mandate verified"], consumed: ["ok", "Paid"], ordered: ["ok", "Ordered"],
  pending: ["warn", "Pending"], pending_approval: ["warn", "Awaiting approval"], prepared: ["neutral", "Prepared"],
  offers_ready: ["info", "Offers ready"], searching: ["info", "Searching"], cart_ready: ["info", "Cart ready"],
  awaiting_wallet_approval: ["warn", "Awaiting Wallet"], approved_for_payment: ["info", "Ready to pay"],
  no_matches: ["neutral", "No matches"], declined: ["bad", "Declined"], rejected: ["bad", "Rejected"], failure: ["bad", "Failed"],
  expired: ["bad", "Expired"], used: ["neutral", "Used"], void: ["neutral", "Void"], unhealthy: ["bad", "Unhealthy"],
};
export const statusTone = (status?: string | null): Tone => (status ? STATUS[status]?.[0] ?? "neutral" : "neutral");
export const statusLabel = (status?: string | null) => (status ? STATUS[status]?.[1] ?? status.replace(/_/g, " ") : "—");

export function Badge({ tone = "neutral", children, dot }: { tone?: Tone; children: ReactNode; dot?: boolean }) {
  return <span className={`badge ${tone}`}>{dot && <i className="dot" />}{children}</span>;
}
export function StatusBadge({ status, label }: { status?: string | null; label?: string }) {
  return <Badge tone={statusTone(status)} dot>{label ?? statusLabel(status)}</Badge>;
}

/* ---------------- Layout primitives ---------------- */
export function PageHeader({ eyebrow, title, description, actions }: { eyebrow: string; title: string; description?: ReactNode; actions?: ReactNode }) {
  return (
    <header className="page-header">
      <div>
        <div className="eyebrow">{eyebrow}</div>
        <h1>{title}</h1>
        {description && <p>{description}</p>}
      </div>
      {actions && <div className="header-actions">{actions}</div>}
    </header>
  );
}

export function Card({ title, subtitle, icon, actions, children, className = "", bodyClass = "card-body" }: {
  title?: ReactNode; subtitle?: ReactNode; icon?: ReactNode; actions?: ReactNode; children?: ReactNode; className?: string; bodyClass?: string;
}) {
  return (
    <section className={`card ${className}`}>
      {title && (
        <div className="card-head">
          <div><h2>{icon}{title}</h2>{subtitle && <p>{subtitle}</p>}</div>
          {actions}
        </div>
      )}
      {children !== undefined && <div className={bodyClass}>{children}</div>}
    </section>
  );
}

export function Stat({ label, value, unit, hint, icon, meter }: {
  label: string; value: ReactNode; unit?: string; hint?: ReactNode; icon?: ReactNode; meter?: { value: number; tone?: "warn" | "bad" };
}) {
  return (
    <div className="card stat">
      <div className="label">{label}{icon}</div>
      <div className="value">{value}{unit && <small>{unit}</small>}</div>
      {meter && <div className={`meter ${meter.tone ?? ""}`}><i style={{ width: `${Math.min(100, Math.max(0, meter.value))}%` }} /></div>}
      {hint && <div className="hint">{hint}</div>}
    </div>
  );
}

export function KV({ rows, compact }: { rows: [ReactNode, ReactNode][]; compact?: boolean }) {
  return <dl className={`kv ${compact ? "compact" : ""}`}>{rows.map(([k, v], i) => <div key={i}><dt>{k}</dt><dd>{v}</dd></div>)}</dl>;
}

export type CheckState = "pass" | "fail" | "wait";
export function Checks({ items }: { items: { name: string; state: CheckState; detail?: ReactNode }[] }) {
  return (
    <div className="checks">
      {items.map((item) => (
        <div key={item.name} className={`check ${item.state}`}>
          {item.state === "pass" ? <CircleCheck /> : item.state === "fail" ? <CircleX /> : <CircleDashed />}
          <span className="name">{item.name}</span>
          {item.detail && <span className="detail">{item.detail}</span>}
        </div>
      ))}
    </div>
  );
}

export function Empty({ icon, title, children }: { icon?: ReactNode; title: string; children?: ReactNode }) {
  return <div className="empty">{icon ?? <CircleDashed />}<strong>{title}</strong>{children && <span>{children}</span>}</div>;
}

export function Alert({ tone = "info", children }: { tone?: "error" | "success" | "info" | "warn"; children: ReactNode }) {
  const Icon = tone === "error" ? CircleX : tone === "success" ? CircleCheck : tone === "warn" ? CircleAlert : Info;
  return <div className={`alert ${tone}`} role={tone === "error" ? "alert" : "status"}><Icon /><div>{children}</div></div>;
}

export function Spinner() {
  return <LoaderCircle className="spin" size={16} />;
}

export function Segmented<T extends string>({ value, options, onChange, label }: { value: T; options: { value: T; label: string }[]; onChange: (v: T) => void; label: string }) {
  return (
    <div className="segmented" role="group" aria-label={label}>
      {options.map((o) => <button key={o.value} className={o.value === value ? "on" : ""} aria-pressed={o.value === value} onClick={() => onChange(o.value)}>{o.label}</button>)}
    </div>
  );
}

export function Thumb({ productId, name, size }: { productId: string; name: string; size?: number }) {
  const src = productImage(productId);
  return (
    <div className="thumb" style={size ? { width: size, height: size } : undefined}>
      {src ? <img src={src} alt={name} /> : name.slice(0, 2).toUpperCase()}
    </div>
  );
}

/** Remaining time until an ISO timestamp, refreshed every second. */
export function useCountdown(iso?: string | null) {
  const [now, setNow] = useState(Date.now());
  useEffect(() => {
    const timer = window.setInterval(() => setNow(Date.now()), 1000);
    return () => window.clearInterval(timer);
  }, []);
  if (!iso) return { seconds: 0, label: "—" };
  const seconds = Math.max(0, Math.floor((new Date(iso).getTime() - now) / 1000));
  return { seconds, label: `${String(Math.floor(seconds / 60)).padStart(2, "0")}:${String(seconds % 60).padStart(2, "0")}` };
}

/* ---------------- App-wide context: toasts + technical-details switch ---------------- */
type Toast = { id: number; tone: "ok" | "bad" | "info"; text: string };
export type Theme = "dark" | "light";
type AppCtx = { notify: (tone: Toast["tone"], text: string) => void; technical: boolean; setTechnical: (v: boolean) => void; theme: Theme; toggleTheme: () => void };
const Ctx = createContext<AppCtx>({ notify: () => undefined, technical: false, setTechnical: () => undefined, theme: "dark", toggleTheme: () => undefined });

function initialTheme(): Theme {
  const saved = localStorage.getItem("agentpay.theme");
  if (saved === "light" || saved === "dark") return saved;
  return window.matchMedia?.("(prefers-color-scheme: light)").matches ? "light" : "dark";
}
export const useApp = () => useContext(Ctx);

export function AppProvider({ children }: { children: ReactNode }) {
  const [toasts, setToasts] = useState<Toast[]>([]);
  const [technical, setTechnical] = useState(false);
  const [theme, setTheme] = useState<Theme>(initialTheme);
  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    localStorage.setItem("agentpay.theme", theme);
  }, [theme]);
  const toggleTheme = useCallback(() => setTheme((t) => (t === "dark" ? "light" : "dark")), []);
  const notify = useCallback((tone: Toast["tone"], text: string) => {
    const id = Date.now() + Math.random();
    setToasts((list) => [...list.slice(-1), { id, tone, text }]);
    window.setTimeout(() => setToasts((list) => list.filter((t) => t.id !== id)), 4200);
  }, []);
  return (
    <Ctx.Provider value={{ notify, technical, setTechnical, theme, toggleTheme }}>
      {children}
      <div className="toasts" aria-live="polite">
        {toasts.map((t) => (
          <div key={t.id} className={`toast ${t.tone}`}>
            {t.tone === "ok" ? <CircleCheck /> : t.tone === "bad" ? <CircleX /> : <Info />}<span>{t.text}</span>
          </div>
        ))}
      </div>
    </Ctx.Provider>
  );
}

/** Show a value only when "technical details" is switched on. */
export function Tech({ children }: { children: ReactNode }) {
  return useApp().technical ? <>{children}</> : null;
}

export function ThemeToggle() {
  const { theme, toggleTheme } = useApp();
  const next = theme === "dark" ? "light" : "dark";
  return (
    <button className="btn ghost theme-btn" onClick={toggleTheme} aria-label={`Switch to ${next} theme`} title={`Switch to ${next} theme`}>
      {theme === "dark" ? <Sun /> : <Moon />}
    </button>
  );
}
