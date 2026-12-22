/** Convert Audit response data into labels, status indicators, and JSON exports. */

import type { AuditEvent } from "../api";
import {
  ADMIN_EVENT,
  AUDIT_COMPONENT,
  CLARIFICATION_EVENT,
  JSON_INDENT,
  MILLISECONDS_PER_MINUTE,
  MINUTES_PER_HOUR,
} from "./constants";

export type AuditLogEvent = AuditEvent & { details?: Record<string, unknown> };
export type HealthSummary = Record<string, { status: string; owner: string; response_time_ms: number }>;
export type Tone = "ok" | "warn" | "bad" | "idle";

const COMPONENT_LABELS: Record<string, string> = {
  "shopping-agent": "Shopping Agent",
  merchant: "Merchant",
  "secure-wallet": "Secure Wallet",
  "mock-bank": "Mock Bank",
  [AUDIT_COMPONENT]: "Audit",
};

const ACTION_LABELS: Record<string, string> = {
  "shopping.session.created": "Shopping request captured",
  "shopping.catalogue.searched": "Catalogue searched",
  [CLARIFICATION_EVENT]: "Shopping request unclear",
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
  [ADMIN_EVENT.RESET]: "Admin reset",
  [ADMIN_EVENT.PREPARE]: "Admin prepared component",
  [ADMIN_EVENT.SCENARIO_PREPARED]: "Admin scenario prepared",
};

/** Format a component identifier for display. */
export function component(name: string) {
  return COMPONENT_LABELS[name] ?? name;
}

/** Format an event type using its label or a human-readable version of its identifier. */
export function action(eventType: string) {
  if (ACTION_LABELS[eventType]) return ACTION_LABELS[eventType];
  const text = eventType.replaceAll(/[._]/g, " ");
  return text.charAt(0).toUpperCase() + text.slice(1);
}

/** Map an outcome or health status to its display tone. */
export function tone(outcome: string): Tone {
  if (/success|approved|healthy|completed/.test(outcome)) return "ok";
  if (/fail|reject|declin|error|unavailable|unhealthy/.test(outcome)) return "bad";
  if (/pending|degraded|slow/.test(outcome)) return "warn";
  return "idle";
}

/** Identify events displayed in the rejection log. */
export function isRejection(event: AuditLogEvent) {
  return tone(event.outcome) === "bad" || event.event_type === CLARIFICATION_EVENT;
}

/** Return the event's rejection reason for display. */
export function reasonOf(event: AuditLogEvent) {
  if (event.event_type === CLARIFICATION_EVENT) return "no clear product, budget or quantity";
  const reason = event.details?.reason;
  return typeof reason === "string" ? reason.replaceAll("_", " ") : "—";
}

/** Format an event timestamp relative to the supplied clock. */
export function ago(value: string, now = Date.now()) {
  const minutes = Math.round((now - new Date(value).getTime()) / MILLISECONDS_PER_MINUTE);
  if (Number.isNaN(minutes)) return "";
  if (minutes < 1) return "just now";
  if (minutes < MINUTES_PER_HOUR) return `${minutes} min ago`;
  return new Date(value).toLocaleTimeString();
}

/** Render an ISO timestamp as local time. */
export function time(value: string) {
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? "" : date.toLocaleTimeString();
}

/** Preserve the API error message or use a fallback if none is provided. */
export function requestError(cause: unknown, fallback: string) {
  return cause instanceof Error && cause.message ? cause.message : fallback;
}

/** Download the supplied Audit data as formatted JSON. */
export function download(name: string, data: unknown) {
  const url = URL.createObjectURL(
    new Blob([JSON.stringify(data, null, JSON_INDENT)], { type: "application/json" }),
  );
  const link = document.createElement("a");
  link.href = url;
  link.download = name;
  link.click();
  URL.revokeObjectURL(url);
}

/** Render a labeled audit status indicator. */
export function Chip({ label, tone: chipTone }: { label: string; tone: Tone }) {
  return <span className={`audit-chip ${chipTone}`}>{label.charAt(0).toUpperCase() + label.slice(1)}</span>;
}

/** Render a badge for the named component. */
export function ComponentTag({ name }: { name: string }) {
  return <span className={`audit-tag ${name}`}>{component(name)}</span>;
}
