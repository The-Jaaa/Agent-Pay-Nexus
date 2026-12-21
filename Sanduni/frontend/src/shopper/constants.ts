/** Shopping view defaults and the status and progress values shared by its components. */

export const SESSION_STATUS = {
  clarificationRequired: "clarification_required",
  offersReady: "offers_ready",
  awaitingWalletApproval: "awaiting_wallet_approval",
  approvedForPayment: "approved_for_payment",
  checkoutRejected: "checkout_rejected",
  completed: "completed",
  paymentRejected: "payment_rejected",
  noOffers: "no_offers",
} as const;

export const PROGRESS_STEP = {
  clarificationRequired: SESSION_STATUS.clarificationRequired,
  catalogueSearch: "catalogue_search",
  walletHandoff: "wallet_handoff",
  checkoutPending: "checkout_pending",
  checkoutAccepted: "checkout_accepted",
  checkoutRejected: SESSION_STATUS.checkoutRejected,
  completed: SESSION_STATUS.completed,
  paymentRejected: SESSION_STATUS.paymentRejected,
} as const;

export const INTERPRETATION_SOURCE = { gemini: "gemini", rules: "rules" } as const;
export const LLM_ROUTE = { gateway: "gateway", direct: "direct" } as const;
export const DEFAULT_REQUEST = "wireless noise cancelling headphones";
export const DEFAULT_BUDGET = "150";
const LAPTOP_EXAMPLE_BUDGET = "1500";
const TWO_HEADPHONES_EXAMPLE_BUDGET = "300";
export const EXAMPLE_REQUESTS = [
  { query: "Find headphones under $" + DEFAULT_BUDGET, budget: DEFAULT_BUDGET },
  { query: "laptop under $" + LAPTOP_EXAMPLE_BUDGET, budget: LAPTOP_EXAMPLE_BUDGET },
  { query: "2 headphones under $" + TWO_HEADPHONES_EXAMPLE_BUDGET, budget: TWO_HEADPHONES_EXAMPLE_BUDGET },
] as const;
export const BUDGET_DECIMAL_PLACES = 2;
export const BUDGET_INCREMENT = 10 ** -BUDGET_DECIMAL_PLACES;
export const INITIAL_OFFER_COUNT = 12;
export const PROGRESS_POLL_INTERVAL_MS = 4000;
export const CATALOGUE_IMAGE_PREFIX = "/catalogue/";
