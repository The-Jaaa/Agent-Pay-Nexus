import { PackageOpen, TriangleAlert } from "lucide-react";

export function money(value: number | string) { return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(Number(value)); }

export function Status({ value }: { value: string }) { const tone = /success|approved|healthy|completed|active|authorized|consumed/.test(value) ? "ok" : /fail|reject|declin|error/.test(value) ? "bad" : "warn"; return <span className={`status ${tone}`}>{value.replaceAll("_", " ")}</span>; }

export function ErrorBox({ error }: { error: string }) { return error ? <div className="alert error" role="alert"><TriangleAlert size={16} aria-hidden="true" /> {error}</div> : null; }

export function Metric({label,value}:{label:string;value:string|number}){return <div className="card metric"><span>{label}</span><strong>{value}</strong></div>}

export function Empty({ text }: { text: string }) {
  return <div className="empty"><PackageOpen size={28} strokeWidth={1.5} aria-hidden="true" /><p>{text}</p></div>;
}

export function Skeleton({ rows = 3 }: { rows?: number }) {
  return <div className="skeleton" aria-hidden="true">
    {Array.from({ length: rows }, (_, index) => <div className="skeleton-row" key={index}><span /><span /></div>)}
  </div>;
}
