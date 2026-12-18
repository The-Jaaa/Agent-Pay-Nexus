import { useState } from "react";
import type { Checkout, Product } from "../api";
import { ProductArtwork } from "../components/ProductArtwork";

export type MerchantProduct = Product & { category?: string | null; image_url?: string | null };
export type Category = { slug: string; label: string; count: number };

export type Order = { id: string; checkout_id: string; payment_transaction_id?: string; status: string; completed_at?: string };
export type Tone = "ok" | "warn" | "bad" | "idle";

export const LOW_STOCK = 5;

export function sku(product: Product) {
  return `SKU-${product.id.replace(/^product[-_]/, "").toUpperCase()}`;
}

export function short(id: string) {
  return `#${id.replace(/^[a-z]+_/, "").slice(-6).toUpperCase()}`;
}

export function stockState(stock: number): { label: string; tone: Tone } {
  if (stock <= 0) return { label: "Out of stock", tone: "bad" };
  if (stock <= LOW_STOCK) return { label: `Low stock · ${stock}`, tone: "warn" };
  return { label: `In stock · ${stock}`, tone: "ok" };
}

export const CHECKOUT_STATUS: Record<string, { label: string; tone: Tone }> = {
  pending_approval: { label: "Awaiting approval", tone: "warn" },
  verified: { label: "Mandate verified", tone: "ok" },
  completed: { label: "Completed", tone: "ok" },
  payment_rejected: { label: "Payment rejected", tone: "bad" },
  rejected: { label: "Rejected", tone: "bad" },
  superseded: { label: "Superseded", tone: "idle" },
  expired: { label: "Expired", tone: "idle" },
};

export function checkoutState(row: Checkout, now = Date.now()) {
  if (row.status === "pending_approval" && isExpired(row, now)) return CHECKOUT_STATUS.expired;
  return CHECKOUT_STATUS[row.status] ?? { label: row.status.replaceAll("_", " "), tone: "idle" as Tone };
}

export function isExpired(row: Checkout, now = Date.now()) {
  return Boolean(row.expires_at) && new Date(row.expires_at!).getTime() <= now;
}

export function isOpen(row: Checkout, now = Date.now()) {
  return row.status === "pending_approval" && !isExpired(row, now);
}

export function countdown(expiresAt: string | null, now = Date.now()) {
  const seconds = Math.max(0, Math.floor(((expiresAt ? new Date(expiresAt).getTime() : now) - now) / 1000));
  return `${String(Math.floor(seconds / 60)).padStart(2, "0")}:${String(seconds % 60).padStart(2, "0")}`;
}

export function ago(value?: string, now = Date.now()) {
  if (!value) return "—";
  const minutes = Math.round((now - new Date(value).getTime()) / 60000);
  if (Number.isNaN(minutes)) return "—";
  if (minutes < 1) return "just now";
  if (minutes < 60) return `${minutes} min ago`;
  return new Date(value).toLocaleTimeString();
}

export function Chip({ label, tone }: { label: string; tone: Tone }) {
  return <span className={`merchant-chip ${tone}`}>{label}</span>;
}

export function Art({ name, imageUrl, category }: { name: string; imageUrl?: string | null; category?: string | null }) {
  const [failedUrl, setFailedUrl] = useState<string>();
  if (imageUrl && failedUrl !== imageUrl) {
    return <img className="merchant-art merchant-thumbnail" src={imageUrl} alt={name} loading="lazy"
      onError={() => setFailedUrl(imageUrl)} />;
  }
  return <span className="merchant-art" aria-hidden="true"><ProductArtwork name={name} category={category} /></span>;
}
