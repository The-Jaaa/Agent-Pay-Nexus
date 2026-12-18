type InterpretationSource = "gemini" | "rules";

export type Understood = {
  keywords: string[];
  max_price: string;
  quantity: number;
  interpreted_by?: InterpretationSource;
};

export type ShoppingSession = {
  id: string;
  trace_id: string;
  status: string;
  query: string;
  budget: string;
  currency: string;
  understood: Understood;
  interpreted_by?: InterpretationSource;
  llm_route?: "gateway" | "direct";
  clarification?: string;
};

export type Offer = {
  product_id: string;
  name: string;
  price: string;
  currency: string;
  stock: number;
  category: string | null;
  image_url: string | null;
};

export type Progress = { step: string; message: string; created_at: string };

/** One shopping request made from this browser tab, kept so the Activity view can list it later. */
export type RequestRecord = {
  session: ShoppingSession;
  offers: Offer[];
  selected?: Offer;
  checkoutId?: string;
  status: string;
  createdAt: string;
};

export type ShopperState = { requests: RequestRecord[]; currentId?: string };

const STORAGE_KEY = "agentpay.shopper.v1";

export function loadState(): ShopperState {
  try {
    const raw = sessionStorage.getItem(STORAGE_KEY);
    const parsed = raw ? JSON.parse(raw) as ShopperState : undefined;
    if (parsed && Array.isArray(parsed.requests)) return parsed;
  } catch {
    // Unreadable storage starts a fresh history.
  }
  return { requests: [] };
}

export function saveState(state: ShopperState) {
  try {
    sessionStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  } catch {
    // Storage can be unavailable (private mode); the in-memory state still works.
  }
}

/** Session status reached after each progress step recorded by the Shopping Agent. */
const STATUS_AFTER_STEP: Record<string, string> = {
  clarification_required: "clarification_required",
  catalogue_search: "offers_ready",
  wallet_handoff: "awaiting_wallet_approval",
  checkout_pending: "awaiting_wallet_approval",
  checkout_accepted: "approved_for_payment",
  checkout_rejected: "checkout_rejected",
  completed: "completed",
  payment_rejected: "payment_rejected",
};

export function statusFromProgress(fallback: string, rows: Progress[]): string {
  for (let index = rows.length - 1; index >= 0; index -= 1) {
    const status = STATUS_AFTER_STEP[rows[index].step];
    if (status) return status;
  }
  return fallback;
}

export const STATUS_LABEL: Record<string, string> = {
  clarification_required: "Needs clarification",
  offers_ready: "Offers ready",
  awaiting_wallet_approval: "Awaiting your approval",
  approved_for_payment: "Approved, payment in progress",
  checkout_rejected: "Rejected",
  completed: "Order completed",
  payment_rejected: "Payment rejected",
  no_offers: "No match",
};

export const TERMINAL = new Set(["clarification_required", "no_offers", "checkout_rejected", "completed", "payment_rejected"]);

export function statusTone(status: string): "ok" | "warn" | "bad" {
  if (status === "completed" || status === "approved_for_payment") return "ok";
  if (status === "checkout_rejected" || status === "payment_rejected") return "bad";
  return "warn";
}

export const STEP_LABEL: Record<string, string> = {
  clarification_required: "Clarification requested",
  catalogue_search: "Merchant catalogue searched",
  wallet_handoff: "Checkout sent to Secure Wallet",
  checkout_pending: "Approval pending in Secure Wallet",
  checkout_accepted: "Checkout mandate accepted by Merchant",
  checkout_rejected: "Checkout rejected",
  completed: "Order completed",
  payment_rejected: "Payment or order rejected",
};

export function stepLabel(step: string) {
  return STEP_LABEL[step] ?? step.replaceAll("_", " ");
}

export function lineTotal(offer: Offer, quantity: number) {
  return Number(offer.price) * quantity;
}

export function describeUnderstood(understood: Understood, money: (value: number | string) => string) {
  const words = understood.keywords.length ? understood.keywords.join(", ") : "no product words";
  return `I understood: ${words} · total up to ${money(understood.max_price)} · quantity ${understood.quantity}`;
}

export function interpretationLabel(session: ShoppingSession) {
  const source = session.understood.interpreted_by ?? session.interpreted_by;
  if (source === "gemini" && session.llm_route === "gateway") return "Read by Gemini via WSO2 AI Gateway";
  if (source === "gemini") return "Read by Gemini";
  if (source === "rules") return "Read by rules";
  return undefined;
}

/** A search that returned nothing stays "no match" rather than "offers ready". */
export function settledStatus(record: Pick<RequestRecord, "offers">, status: string) {
  return status === "offers_ready" && record.offers.length === 0 ? "no_offers" : status;
}

export function statusLabel(status: string) {
  return STATUS_LABEL[status] ?? status.replaceAll("_", " ");
}
