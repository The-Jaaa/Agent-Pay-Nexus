import { useCallback, useEffect, useRef, useState } from "react";

/** Runtime configuration from /config.js (a Choreo file mount in deployed environments). */
type RuntimeConfig = { apiUrl?: string; managedAuth?: boolean; auditToken?: string; adminToken?: string };
declare global { interface Window { configs?: RuntimeConfig } }
const runtime: RuntimeConfig = (typeof window !== "undefined" && window.configs) || {};

export const API_BASE = (runtime.apiUrl || import.meta.env.VITE_API_URL || "http://localhost:8000/api").replace(/\/$/, "");
export const MANAGED_AUTH = Boolean(runtime.managedAuth);
export const AUDIT_HEADERS = { "X-Audit-Token": runtime.auditToken || import.meta.env.VITE_AUDIT_TOKEN || "agentpay-demo-auditor" };
export const ADMIN_HEADERS = { "X-Admin-Token": runtime.adminToken || import.meta.env.VITE_ADMIN_TOKEN || "agentpay-demo-admin" };

/** Choreo managed authentication helpers (no-ops locally). */
export const auth = {
  login: () => { window.location.href = "/auth/login"; },
  logout: () => {
    const hint = document.cookie.split("; ").find((c) => c.startsWith("session_hint="))?.split("=")[1] ?? "";
    window.location.href = `/auth/logout?session_hint=${hint}`;
  },
  userinfo: async (): Promise<{ email?: string; name?: string; sub?: string } | null> => {
    const response = await fetch("/auth/userinfo", { credentials: "include" });
    return response.ok ? response.json() : null;
  },
};

export class ApiError extends Error {
  constructor(message: string, public status: number) {
    super(message);
  }
}

export async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    credentials: MANAGED_AUTH ? "include" : "same-origin",
    ...init,
    headers: { "Content-Type": "application/json", ...(init?.headers || {}) },
  });
  const data = await response.json().catch(() => ({}));
  if (response.status === 401 && MANAGED_AUTH) {
    auth.login();  // Choreo session expired
  }
  if (!response.ok) {
    const detail = typeof data.detail === "string" ? data.detail : `Request failed (${response.status})`;
    throw new ApiError(detail, response.status);
  }
  return data as T;
}

export const post = <T,>(path: string, body?: unknown, headers?: Record<string, string>) =>
  api<T>(path, { method: "POST", body: body === undefined ? undefined : JSON.stringify(body), headers });

/** Load data from the API, refresh on demand and (optionally) on an interval. */
export function useApi<T>(path: string | null, options: { interval?: number; headers?: Record<string, string> } = {}) {
  const [data, setData] = useState<T | undefined>(undefined);
  const [error, setError] = useState<string>("");
  const [loading, setLoading] = useState<boolean>(Boolean(path));
  const headersRef = useRef(options.headers);
  const reload = useCallback(async () => {
    if (!path) return;
    try {
      setData(await api<T>(path, { headers: headersRef.current }));
      setError("");
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  }, [path]);
  useEffect(() => {
    reload();
    if (!options.interval) return;
    const timer = window.setInterval(reload, options.interval);
    return () => window.clearInterval(timer);
  }, [reload, options.interval]);
  return { data, error, loading, reload };
}

/** Live session progress over Server-Sent Events (UML ProgressStream), with polling as the fallback.
 *  "live": connected; "reconnecting": the browser is retrying (it resumes after the last step it received);
 *  "ended": the purchase is completed; "polling": streaming isn't available, so the list refreshes every 3 s. */
export type StreamState = "connecting" | "live" | "reconnecting" | "ended" | "polling";
const MAX_STREAM_FAILURES = 3;

export function useProgressStream(sessionId: string | null) {
  const [steps, setSteps] = useState<Progress[]>([]);
  const [state, setState] = useState<StreamState>("connecting");
  const [status, setStatus] = useState<string | null>(null);
  const polled = useApi<Progress[]>(state === "polling" && sessionId ? `/shopping/sessions/${sessionId}/progress` : null, { interval: 3000 });
  useEffect(() => {
    setSteps([]);
    setStatus(null);
    if (!sessionId) return;
    if (typeof EventSource === "undefined") { setState("polling"); return; }
    setState("connecting");
    let failures = 0;
    const source = new EventSource(`${API_BASE}/shopping/sessions/${sessionId}/events`, { withCredentials: MANAGED_AUTH });
    const read = (event: Event) => JSON.parse((event as MessageEvent).data);
    source.addEventListener("open", () => { failures = 0; setState("live"); });
    source.addEventListener("progress", (event) => { setSteps((list) => [...list, read(event) as Progress]); setState("live"); });
    source.addEventListener("status", (event) => setStatus(read(event).status));
    source.addEventListener("end", (event) => { setStatus(read(event).status); setState("ended"); source.close(); });
    // "timeout": the server closed an idle stream; the browser reconnects by itself and resumes (Last-Event-ID).
    source.onerror = () => {
      failures += 1;
      if (source.readyState === EventSource.CLOSED || failures >= MAX_STREAM_FAILURES) { source.close(); setState("polling"); }
      else setState("reconnecting");
    };
    return () => source.close();
  }, [sessionId]);
  return { steps: state === "polling" ? polled.data ?? [] : steps, state, status };
}

export type Product = { id: string; merchant_id: string; name: string; description: string; price: number; currency: string; stock: number };
export type AgentConstraints = {
  keywords?: string[]; max_price?: string | null; min_price?: string | null; sort?: "relevance" | "price_low" | "price_high";
  quantity?: number; required?: string[]; excluded?: string[];
  /** Who read the request: Claude ("ai") or the rules; the note says why the rules were used when the AI was on. */
  interpreter?: "ai" | "rules"; interpreter_note?: string | null;
} & Record<string, unknown>;
/** When nothing fits: the closest match (and the budget it needs), or examples of what the merchant sells. */
export type AgentSuggestion =
  | { reason: "closest_match"; product_id: string; name: string; unit_price: number; budget_needed: number }
  | { reason: "not_sold"; examples: string[] };
export type ShoppingSession = {
  id: string; trace_id: string; status: string; budget: number; query: string; constraints: AgentConstraints;
  products: (Product & { matched?: string[] })[]; quantity: number; understood: string; total_matches: number;
  suggestion: AgentSuggestion | null; refined?: boolean;
};
export type SessionSummary = { id: string; trace_id: string; status: string; budget: number; original_intent: string; constraints?: AgentConstraints; created_at: string };
export type Progress = { step: string; message: string; trace_id?: string; created_at: string };
export type CheckoutItem = { product_id: string; name: string; quantity: number; unit_price: string };
export type Checkout = {
  id: string; cart_id: string; session_id: string; merchant_id: string; items: CheckoutItem[]; total: number; currency: string;
  status: string; expires_at: string; checkout_hash: string; merchant_evidence: string; evidence_verified: boolean;
  evidence_problem?: string | null; constraints: { keywords?: string[] } & Record<string, unknown>; original_intent: string;
  budget: number | null; approval_status: string | null;
};
export type Mandate = {
  id: string; type: "CheckoutMandate" | "PaymentMandate"; checkout_id: string; status: string; schema_version: string;
  payload_hash: string; checkout_hash: string; expires_at: string; credential_id: string | null; signer_role: string | null; key_id: string | null;
};
export type Payment = {
  id: string; checkout_id: string; amount: number; currency: string; status: string; outcome: string; reason?: string | null;
  idempotency_key: string; receipt_reference?: string | null; replayed: boolean;
};
export type LedgerEntry = { id: string; transaction_id: string; account_id: string; amount: number; type: string; balance_after: number; created_at: string };
export type Account = { id: string; owner_id: string; masked_number: string; balance: number; limit: number; daily_limit: number; currency: string; status: string };
export type Order = { id: string; checkout_id: string; payment_transaction_id: string; status: string; completed_at: string };
export type AuditEvent = {
  id: string; trace_id: string; transaction_id?: string | null; session_id?: string | null; actor_id: string; component: string;
  event_type: string; outcome: string; details: Record<string, unknown>; created_at: string;
};
export type Health = { component: string; status: string; owner: string; latency_ms: number; checked_at: string };
export type WalletPaymentResult = { payment: Payment; order: { id: string; status: string; replayed: boolean } | null; forward_error: string | null };

export const money = (value: number | string, currency = "USD") =>
  new Intl.NumberFormat("en-US", { style: "currency", currency }).format(Number(value));
export const shortId = (id?: string | null) => (id ? `#${id.split("_").pop()?.slice(-6).toUpperCase()}` : "—");
export const time = (iso?: string | null) => (iso ? new Date(iso).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" }) : "—");
export const relative = (iso?: string | null) => {
  if (!iso) return "—";
  const seconds = Math.round((Date.now() - new Date(iso).getTime()) / 1000);
  if (seconds < 45) return "just now";
  if (seconds < 3600) return `${Math.round(seconds / 60)} min ago`;
  if (seconds < 86400) return `${Math.round(seconds / 3600)} h ago`;
  return new Date(iso).toLocaleDateString();
};
export const humanize = (value: string) => value.replace(/[._]/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
export const productImage = (productId: string) =>
  ["product-sony", "product-jbl", "product-keyboard"].includes(productId) ? `/products/${productId}.png` : null;
