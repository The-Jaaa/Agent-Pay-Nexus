/** Merchant view data, formatters, and reusable status and artwork components. */
import { useState } from "react";
import type { Checkout, Product } from "../api";
import { ProductArtwork } from "../components/ProductArtwork";
import {
  CHECKOUT_STATUS,
  DISPLAY_TIME_DIGITS,
  LOW_STOCK_THRESHOLD,
  MILLISECONDS_PER_MINUTE,
  MILLISECONDS_PER_SECOND,
  MINUTES_PER_HOUR,
  SECONDS_PER_MINUTE,
  SHORT_IDENTIFIER_LENGTH,
} from "./constants";

export type MerchantProduct = Product & { category?: string | null; image_url?: string | null };
export type Category = { slug: string; label: string; count: number };

export type Order = {
  id: string;
  checkout_id: string;
  payment_transaction_id?: string;
  status: string;
  completed_at?: string;
};
export type Tone = "ok" | "warn" | "bad" | "idle";

/** Format the product identifier as a display SKU. */
export function productSku(product: Product) {
  return `SKU-${product.id.replace(/^product[-_]/, "").toUpperCase()}`;
}

/** Format the last characters of a workflow identifier for a compact display. */
export function shortIdentifier(id: string) {
  return `#${id
    .replace(/^[a-z]+_/, "")
    .slice(-SHORT_IDENTIFIER_LENGTH)
    .toUpperCase()}`;
}

/** Return the label and colour for the available stock quantity. */
export function stockState(stock: number): { label: string; tone: Tone } {
  if (stock <= 0) return { label: "Out of stock", tone: "bad" };
  if (stock <= LOW_STOCK_THRESHOLD) return { label: `Low stock · ${stock}`, tone: "warn" };
  return { label: `In stock · ${stock}`, tone: "ok" };
}

const CHECKOUT_BADGES: Record<string, { label: string; tone: Tone }> = {
  [CHECKOUT_STATUS.PENDING_APPROVAL]: { label: "Awaiting approval", tone: "warn" },
  [CHECKOUT_STATUS.VERIFIED]: { label: "Mandate verified", tone: "ok" },
  [CHECKOUT_STATUS.COMPLETED]: { label: "Completed", tone: "ok" },
  [CHECKOUT_STATUS.PAYMENT_REJECTED]: { label: "Payment rejected", tone: "bad" },
  [CHECKOUT_STATUS.REJECTED]: { label: "Rejected", tone: "bad" },
  [CHECKOUT_STATUS.SUPERSEDED]: { label: "Superseded", tone: "idle" },
  [CHECKOUT_STATUS.EXPIRED]: { label: "Expired", tone: "idle" },
};

/** Display the checkout status, including pending price holds that have expired. */
export function checkoutState(checkout: Checkout, now = Date.now()): { label: string; tone: Tone } {
  if (checkout.status === CHECKOUT_STATUS.PENDING_APPROVAL && isExpired(checkout, now))
    return CHECKOUT_BADGES[CHECKOUT_STATUS.EXPIRED];
  return CHECKOUT_BADGES[checkout.status] ?? { label: checkout.status.replaceAll("_", " "), tone: "idle" };
}

function isExpired(checkout: Checkout, now: number) {
  return Boolean(checkout.expires_at && new Date(checkout.expires_at).getTime() <= now);
}

/** Return whether the checkout is still awaiting approval with a valid price hold. */
export function isOpen(checkout: Checkout, now = Date.now()) {
  return checkout.status === CHECKOUT_STATUS.PENDING_APPROVAL && !isExpired(checkout, now);
}

/** Format the time remaining on a checkout hold in minutes and seconds. */
export function countdown(expiresAt: string | null, now = Date.now()) {
  const seconds = Math.max(
    0,
    Math.floor(((expiresAt ? new Date(expiresAt).getTime() : now) - now) / MILLISECONDS_PER_SECOND),
  );
  return `${String(Math.floor(seconds / SECONDS_PER_MINUTE)).padStart(DISPLAY_TIME_DIGITS, "0")}:${String(seconds % SECONDS_PER_MINUTE).padStart(DISPLAY_TIME_DIGITS, "0")}`;
}

/** Format a completion timestamp as relative time and older values as local time. */
export function relativeTime(value?: string, now = Date.now()) {
  if (!value) return "—";
  const minutes = Math.round((now - new Date(value).getTime()) / MILLISECONDS_PER_MINUTE);
  if (Number.isNaN(minutes)) return "—";
  if (minutes < 1) return "just now";
  if (minutes < MINUTES_PER_HOUR) return `${minutes} min ago`;
  return new Date(value).toLocaleTimeString();
}

/** Preserve an available request error message and supply a fallback for unknown failures. */
export function requestErrorMessage(cause: unknown, fallback: string): string {
  return cause instanceof Error && cause.message.trim() ? cause.message : fallback;
}

/** Render a status label in its assigned colour. */
export function StatusChip({ label, tone }: { label: string; tone: Tone }) {
  return <span className={`merchant-chip ${tone}`}>{label}</span>;
}

/** Render a product thumbnail or fall back to category artwork. */
export function MerchantProductArt({
  name,
  imageUrl,
  category,
}: {
  name: string;
  imageUrl?: string | null;
  category?: string | null;
}) {
  const [failedUrl, setFailedUrl] = useState<string>();
  if (imageUrl && failedUrl !== imageUrl) {
    return (
      <img
        className="merchant-art merchant-thumbnail"
        src={imageUrl}
        alt={name}
        loading="lazy"
        onError={() => setFailedUrl(imageUrl)}
      />
    );
  }
  return (
    <span className="merchant-art" aria-hidden="true">
      <ProductArtwork name={name} category={category} />
    </span>
  );
}
