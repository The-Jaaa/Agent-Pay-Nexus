/** Wallet API view types, status labels, and shared display helpers. */

import type { Checkout, Mandate } from "../api";
import { Check as CheckIcon, X } from "lucide-react";
import {
  COUNTDOWN_DIGITS,
  ID_PREVIEW_LENGTH,
  MANDATE_STATE,
  MANDATE_TYPE,
  MILLISECONDS_PER_SECOND,
  REVIEW_STATUS,
  SECONDS_PER_MINUTE,
} from "./constants";

export type WalletReview = Checkout & {
  checkout_hash?: string;
  items?: { product_id: string; name: string; quantity: number; unit_price: string }[];
  budget?: string | null;
};

export type Approval = {
  decision?: typeof REVIEW_STATUS.approved | typeof REVIEW_STATUS.rejected;
  mandate_verification?: string;
  payment_outcome?: string;
  order?: { order_id?: string; status: string; reason?: string };
};

export type Tone = "ok" | "warn" | "bad" | "idle";

/** Show the last characters of an identifier in the Wallet views. */
export function shortId(id: string) {
  return `#${id
    .replace(/^[a-z]+_/, "")
    .slice(-ID_PREVIEW_LENGTH)
    .toUpperCase()}`;
}

/** Return milliseconds until expiry, or null when the timestamp is absent or invalid. */
export function millisecondsLeft(expiresAt: string | null, now = Date.now()) {
  if (!expiresAt) return null;
  const left = new Date(expiresAt).getTime() - now;
  return Number.isNaN(left) ? null : left;
}

/** Convert remaining milliseconds into the visible minutes and seconds display. */
export function countdown(milliseconds: number) {
  const seconds = Math.max(0, Math.floor(milliseconds / MILLISECONDS_PER_SECOND));
  return `${String(Math.floor(seconds / SECONDS_PER_MINUTE)).padStart(COUNTDOWN_DIGITS, "0")}:${String(seconds % SECONDS_PER_MINUTE).padStart(COUNTDOWN_DIGITS, "0")}`;
}

export const MANDATE_STATUS: Record<string, { label: string; tone: Tone }> = {
  [MANDATE_STATE.signed]: { label: "Signed", tone: "warn" },
  [MANDATE_STATE.consumed]: { label: "Paid", tone: "ok" },
  [MANDATE_STATE.verified]: { label: "Merchant verified", tone: "ok" },
  [MANDATE_STATE.rejected]: { label: "Rejected", tone: "bad" },
  [MANDATE_STATE.expired]: { label: "Expired", tone: "bad" },
};

/** Return the label and tone for a mandate, including the signed checkout label. */
export function mandateStatus(mandate: Mandate) {
  if (mandate.type === MANDATE_TYPE.checkout && mandate.status === MANDATE_STATE.signed)
    return { label: "Signed by you", tone: "ok" as Tone };
  return (
    MANDATE_STATUS[mandate.status] ?? { label: mandate.status.replaceAll("_", " "), tone: "idle" as Tone }
  );
}

/** Return a review label and tone, preferring the recorded approval state. */
export function reviewStatus(review: WalletReview): { label: string; tone: Tone } {
  const status = review.approval_status ?? review.status;
  if (status === REVIEW_STATUS.pending) return { label: "Awaiting your approval", tone: "warn" };
  if (status === REVIEW_STATUS.approved) return { label: "Approved", tone: "ok" };
  if (status === REVIEW_STATUS.rejected) return { label: "Rejected", tone: "bad" };
  if (status === REVIEW_STATUS.expired) return { label: "Expired", tone: "bad" };
  return { label: status.replaceAll("_", " "), tone: "idle" };
}

/** Render a Wallet status label with its visual tone. */
export function Chip({ label, tone }: { label: string; tone: Tone }) {
  return <span className={`wallet-chip ${tone}`}>{label}</span>;
}

/** Render the result, label and value of a Wallet security check. */
export function Check({ ok, label, value }: { ok: boolean; label: string; value: string }) {
  return (
    <li className={`wallet-check ${ok ? "ok" : "bad"}`}>
      <span aria-hidden="true">{ok ? <CheckIcon size={14} /> : <X size={14} />}</span>
      <strong>{label}</strong>
      <code>{value}</code>
    </li>
  );
}
