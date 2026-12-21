/** Shopper API types, browser history and presentation helpers. */

import { INTERPRETATION_SOURCE, LLM_ROUTE, PROGRESS_STEP, SESSION_STATUS } from "./constants";

type InterpretationSource = (typeof INTERPRETATION_SOURCE)[keyof typeof INTERPRETATION_SOURCE];
type LlmRoute = (typeof LLM_ROUTE)[keyof typeof LLM_ROUTE];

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
  llm_route?: LlmRoute;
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

/** Read saved requests from the current browser tab, defaulting to an empty history. */
export function loadState(): ShopperState {
  try {
    const raw = sessionStorage.getItem(STORAGE_KEY);
    const parsed = raw ? (JSON.parse(raw) as ShopperState) : undefined;
    if (parsed && Array.isArray(parsed.requests)) return parsed;
  } catch {
    // Unreadable storage starts a fresh history.
  }
  return { requests: [] };
}

/** Save request history when the browser allows session storage. */
export function saveState(state: ShopperState) {
  try {
    sessionStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  } catch {
    // Storage can be unavailable (private mode); the in-memory state still works.
  }
}

/** Session status reached after each progress step recorded by the Shopping Agent. */
const STATUS_AFTER_STEP: Record<string, string> = {
  [PROGRESS_STEP.clarificationRequired]: SESSION_STATUS.clarificationRequired,
  [PROGRESS_STEP.catalogueSearch]: SESSION_STATUS.offersReady,
  [PROGRESS_STEP.walletHandoff]: SESSION_STATUS.awaitingWalletApproval,
  [PROGRESS_STEP.checkoutPending]: SESSION_STATUS.awaitingWalletApproval,
  [PROGRESS_STEP.checkoutAccepted]: SESSION_STATUS.approvedForPayment,
  [PROGRESS_STEP.checkoutRejected]: SESSION_STATUS.checkoutRejected,
  [PROGRESS_STEP.completed]: SESSION_STATUS.completed,
  [PROGRESS_STEP.paymentRejected]: SESSION_STATUS.paymentRejected,
};

/** Resolve the latest status-bearing step, defaulting to the previous status. */
export function statusFromProgress(fallback: string, rows: Progress[]): string {
  for (let index = rows.length - 1; index >= 0; index -= 1) {
    const status = STATUS_AFTER_STEP[rows[index].step];
    if (status) return status;
  }
  return fallback;
}

export const STATUS_LABEL: Record<string, string> = {
  [SESSION_STATUS.clarificationRequired]: "Needs clarification",
  [SESSION_STATUS.offersReady]: "Offers ready",
  [SESSION_STATUS.awaitingWalletApproval]: "Awaiting your approval",
  [SESSION_STATUS.approvedForPayment]: "Approved, payment in progress",
  [SESSION_STATUS.checkoutRejected]: "Rejected",
  [SESSION_STATUS.completed]: "Order completed",
  [SESSION_STATUS.paymentRejected]: "Payment rejected",
  [SESSION_STATUS.noOffers]: "No match",
};

export const TERMINAL = new Set<string>([
  SESSION_STATUS.clarificationRequired,
  SESSION_STATUS.noOffers,
  SESSION_STATUS.checkoutRejected,
  SESSION_STATUS.completed,
  SESSION_STATUS.paymentRejected,
]);

/** Choose a status color from the session outcome. */
export function statusTone(status: string): "ok" | "warn" | "bad" {
  if (status === SESSION_STATUS.completed || status === SESSION_STATUS.approvedForPayment) return "ok";
  if (status === SESSION_STATUS.checkoutRejected || status === SESSION_STATUS.paymentRejected) return "bad";
  return "warn";
}

export const STEP_LABEL: Record<string, string> = {
  [PROGRESS_STEP.clarificationRequired]: "Clarification requested",
  [PROGRESS_STEP.catalogueSearch]: "Merchant catalogue searched",
  [PROGRESS_STEP.walletHandoff]: "Checkout sent to Secure Wallet",
  [PROGRESS_STEP.checkoutPending]: "Approval pending in Secure Wallet",
  [PROGRESS_STEP.checkoutAccepted]: "Checkout mandate accepted by Merchant",
  [PROGRESS_STEP.checkoutRejected]: "Checkout rejected",
  [PROGRESS_STEP.completed]: "Order completed",
  [PROGRESS_STEP.paymentRejected]: "Payment or order rejected",
};

/** Return the progress label or a readable form of an unfamiliar step. */
export function stepLabel(step: string) {
  return STEP_LABEL[step] ?? step.replaceAll("_", " ");
}

/** Multiply the displayed unit price by the requested quantity. */
export function lineTotal(offer: Offer, quantity: number) {
  return Number(offer.price) * quantity;
}

/** Describe the parsed search constraints using the supplied money formatter. */
export function describeUnderstood(understood: Understood, money: (value: number | string) => string) {
  const words = understood.keywords.length ? understood.keywords.join(", ") : "no product words";
  return `I understood: ${words} · total up to ${money(understood.max_price)} · quantity ${understood.quantity}`;
}

/** Name the rules or Gemini route used to interpret a request. */
export function interpretationLabel(session: ShoppingSession) {
  const source = session.understood.interpreted_by ?? session.interpreted_by;
  if (source === INTERPRETATION_SOURCE.gemini && session.llm_route === LLM_ROUTE.gateway)
    return "Read by Gemini via WSO2 AI Gateway";
  if (source === INTERPRETATION_SOURCE.gemini) return "Read by Gemini";
  if (source === INTERPRETATION_SOURCE.rules) return "Read by rules";
  return undefined;
}

/** A search that returned nothing stays "no match" rather than "offers ready". */
export function settledStatus(record: Pick<RequestRecord, "offers">, status: string) {
  return status === SESSION_STATUS.offersReady && record.offers.length === 0
    ? SESSION_STATUS.noOffers
    : status;
}

/** Return the visible status label or a readable form of an unfamiliar status. */
export function statusLabel(status: string) {
  return STATUS_LABEL[status] ?? status.replaceAll("_", " ");
}
