export const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8000/api";

export async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...(init?.headers || {}) },
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || `Request failed (${response.status})`);
  return data as T;
}

export type Product = { id: string; name: string; description: string; price: number; currency: string; stock: number };
export type Checkout = { id: string; total: number; currency: string; status: string; approval_status: string; expires_at: string; merchant_evidence: string };
export type Mandate = { id: string; type: string; checkout_id: string; status: string; signer_role: string; key_id: string };
export type Payment = { id: string; checkout_id: string; amount: number; outcome: string; reason?: string; receipt_reference?: string; replayed: boolean };
export type AuditEvent = { id: string; trace_id: string; transaction_id?: string; component: string; event_type: string; outcome: string; created_at: string };
