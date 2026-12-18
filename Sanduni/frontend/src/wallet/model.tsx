import type { Checkout, Mandate } from "../api";
import { Check as CheckIcon, X } from "lucide-react";

export type WalletReview = Checkout & {
  checkout_hash?: string;
  items?: { product_id: string; name: string; quantity: number; unit_price: string }[];
  budget?: string | null;
};

export type Approval = {
  decision?: "approved" | "rejected";
  mandate_verification?: string;
  payment_outcome?: string;
  order?: { order_id?: string; status: string; reason?: string };
};

export type Tone = "ok" | "warn" | "bad" | "idle";

export function short(id: string) {
  return `#${id.replace(/^[a-z]+_/, "").slice(-6).toUpperCase()}`;
}

export function minutesLeft(expiresAt: string | null, now = Date.now()) {
  if (!expiresAt) return null;
  const left = new Date(expiresAt).getTime() - now;
  return Number.isNaN(left) ? null : left;
}

export function countdown(ms: number) {
  const seconds = Math.max(0, Math.floor(ms / 1000));
  return `${String(Math.floor(seconds / 60)).padStart(2, "0")}:${String(seconds % 60).padStart(2, "0")}`;
}

export const MANDATE_STATUS: Record<string, { label: string; tone: Tone }> = {
  user_authorized: { label: "Signed", tone: "warn" },
  consumed: { label: "Paid", tone: "ok" },
  verified: { label: "Merchant verified", tone: "ok" },
  rejected: { label: "Rejected", tone: "bad" },
  expired: { label: "Expired", tone: "bad" },
};

export function mandateStatus(row: Mandate) {
  if (row.type === "CheckoutMandate" && row.status === "user_authorized") return { label: "Signed by you", tone: "ok" as Tone };
  return MANDATE_STATUS[row.status] ?? { label: row.status.replaceAll("_", " "), tone: "idle" as Tone };
}

export function reviewStatus(row: WalletReview): { label: string; tone: Tone } {
  const status = row.approval_status ?? row.status;
  if (status === "pending") return { label: "Awaiting your approval", tone: "warn" };
  if (status === "approved") return { label: "Approved", tone: "ok" };
  if (status === "rejected") return { label: "Rejected", tone: "bad" };
  if (status === "expired") return { label: "Expired", tone: "bad" };
  return { label: status.replaceAll("_", " "), tone: "idle" };
}

export function Chip({ label, tone }: { label: string; tone: Tone }) {
  return <span className={`wallet-chip ${tone}`}>{label}</span>;
}

export function Check({ ok, label, value }: { ok: boolean; label: string; value: string }) {
  return <li className={`wallet-check ${ok ? "ok" : "bad"}`}>
    <span aria-hidden="true">{ok ? <CheckIcon size={14} /> : <X size={14} />}</span><strong>{label}</strong><code>{value}</code>
  </li>;
}
