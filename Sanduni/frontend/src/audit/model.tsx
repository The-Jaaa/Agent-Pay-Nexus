import type { AuditEvent } from "../api";

export type Event = AuditEvent & { details?: Record<string, unknown> };
export type Health = Record<string, { status: string; owner: string; response_time_ms: number }>;
export type Tone = "ok" | "warn" | "bad" | "idle";

export const COMPONENTS: Record<string, string> = {
  "shopping-agent": "Shopping Agent",
  merchant: "Merchant",
  "secure-wallet": "Secure Wallet",
  "mock-bank": "Mock Bank",
  audit: "Audit",
};

const ACTIONS: Record<string, string> = {
  "shopping.session.created": "Shopping request captured",
  "shopping.catalogue.searched": "Catalogue searched",
  "shopping.request.clarification_requested": "Shopping request unclear",
  "cart.created": "Cart created",
  "cart.item.rejected": "Cart item rejected",
  "checkout.creation": "Checkout creation",
  "checkout.jwt.created": "Checkout JWT created",
  "checkout.review.requested": "Wallet review requested",
  "checkout.approval": "Checkout approval",
  "checkout.approved": "Checkout approved",
  "checkout.rejected": "Checkout rejected",
  "checkout.mandate.verified": "Checkout mandate verified",
  "payment.authorization": "Payment authorization",
  "payment.idempotency_conflict": "Idempotency conflict",
  "payment.result.replayed": "Payment result replayed",
  "payment.result.forwarded": "Payment result forwarded",
  "order.completed": "Order completed",
  "order.completion": "Order completion",
  "admin.reset": "Admin reset",
  "admin.prepare": "Admin prepared component",
  "admin.scenario.prepared": "Admin scenario prepared",
};

export function component(name: string) {
  return COMPONENTS[name] ?? name;
}

export function action(type: string) {
  if (ACTIONS[type]) return ACTIONS[type];
  const text = type.replaceAll(/[._]/g, " ");
  return text.charAt(0).toUpperCase() + text.slice(1);
}

export function tone(outcome: string): Tone {
  if (/success|approved|healthy|completed/.test(outcome)) return "ok";
  if (/fail|reject|declin|error|unavailable|unhealthy/.test(outcome)) return "bad";
  if (/pending|degraded|slow/.test(outcome)) return "warn";
  return "idle";
}

export function isRejection(row: Event) {
  return tone(row.outcome) === "bad" || row.event_type === "shopping.request.clarification_requested";
}

export function reasonOf(row: Event) {
  if (row.event_type === "shopping.request.clarification_requested") return "no clear product, budget or quantity";
  const value = row.details?.reason;
  return typeof value === "string" ? value.replaceAll("_", " ") : "—";
}

export function ago(value: string, now = Date.now()) {
  const minutes = Math.round((now - new Date(value).getTime()) / 60000);
  if (Number.isNaN(minutes)) return "";
  if (minutes < 1) return "just now";
  if (minutes < 60) return `${minutes} min ago`;
  return new Date(value).toLocaleTimeString();
}

export function time(value: string) {
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? "" : date.toLocaleTimeString();
}

export function download(name: string, data: unknown) {
  const url = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], { type: "application/json" }));
  const link = document.createElement("a");
  link.href = url;
  link.download = name;
  link.click();
  URL.revokeObjectURL(url);
}

export function Chip({ label, tone: value }: { label: string; tone: Tone }) {
  return <span className={`audit-chip ${value}`}>{label.charAt(0).toUpperCase() + label.slice(1)}</span>;
}

export function ComponentTag({ name }: { name: string }) {
  return <span className={`audit-tag ${name}`}>{component(name)}</span>;
}
