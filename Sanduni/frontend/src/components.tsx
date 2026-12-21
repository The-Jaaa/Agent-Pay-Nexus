import { PackageOpen, TriangleAlert } from "lucide-react";
import { DEFAULT_CURRENCY } from "./constants";

/** Format a numeric or string amount in the demo currency. */
export function money(value: number | string) {
  return new Intl.NumberFormat("en-US", { style: "currency", currency: DEFAULT_CURRENCY }).format(
    Number(value),
  );
}

/** Display a workflow status using the existing semantic badge colours. */
export function Status({ value }: { value: string }) {
  const tone = /success|approved|healthy|completed|active|authorized|consumed/.test(value)
    ? "ok"
    : /fail|reject|declin|error/.test(value)
      ? "bad"
      : "warn";
  return <span className={`status ${tone}`}>{value.replaceAll("_", " ")}</span>;
}

/** Render an accessible error alert when there is a message to display. */
export function ErrorBox({ error }: { error: string }) {
  return error ? (
    <div className="alert error" role="alert">
      <TriangleAlert size={16} aria-hidden="true" /> {error}
    </div>
  ) : null;
}

/** Render a labelled dashboard metric. */
export function Metric({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="card metric">
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}

/** Render the existing empty-state illustration and message. */
export function Empty({ text }: { text: string }) {
  return (
    <div className="empty">
      <PackageOpen size={28} strokeWidth={1.5} aria-hidden="true" />
      <p>{text}</p>
    </div>
  );
}

/** Render the requested number of presentation-only loading rows. */
export function Skeleton({ rows = 3 }: { rows?: number }) {
  return (
    <div className="skeleton" aria-hidden="true">
      {Array.from({ length: rows }, (_, index) => (
        <div className="skeleton-row" key={index}>
          <span />
          <span />
        </div>
      ))}
    </div>
  );
}
