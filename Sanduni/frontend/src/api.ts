import { DEFAULT_API_BASE } from "./constants";

export const API_BASE = import.meta.env.VITE_API_BASE || DEFAULT_API_BASE;

/** Send a correlated API request and return its JSON response, throwing on HTTP errors. */
export async function api<T>(path: string, init?: RequestInit, traceId?: string): Promise<T> {
  const headers = new Headers(init?.headers);
  if (init?.body) headers.set("Content-Type", "application/json");
  if (!headers.has("X-Trace-Id"))
    headers.set("X-Trace-Id", traceId ?? `trace_${crypto.randomUUID().replaceAll("-", "")}`);
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers,
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || `Request failed (${response.status})`);
  return data as T;
}

export type Product = {
  id: string;
  name: string;
  description: string;
  price: string;
  currency: string;
  stock: number;
};
export type Checkout = {
  id: string;
  review_id?: string;
  trace_id?: string;
  merchant_id?: string;
  total: string;
  currency: string;
  status: string;
  approval_status: string | null;
  expires_at: string | null;
  merchant_evidence: string;
};
export type Mandate = {
  id: string;
  type: string;
  checkout_id: string;
  status: string;
  signer_role: string;
  key_id: string;
};
export type Payment = {
  id: string;
  checkout_id: string;
  amount: string;
  outcome: string;
  reason?: string;
  receipt_reference?: string;
  replayed: boolean;
};
export type AuditEvent = {
  id: string;
  trace_id: string;
  transaction_id?: string;
  component: string;
  event_type: string;
  outcome: string;
  created_at: string;
};
