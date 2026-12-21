/** Wallet workflow values, view labels, and display limits. */

export const REVIEW_STATUS = {
  pending: "pending",
  approved: "approved",
  rejected: "rejected",
  expired: "expired",
} as const;

export const PAYMENT_OUTCOME = {
  approved: REVIEW_STATUS.approved,
  declined: "declined",
  rejected: REVIEW_STATUS.rejected,
  notSubmitted: "not_submitted",
} as const;

export const MANDATE_VERIFICATION = {
  accepted: "accepted",
  rejected: REVIEW_STATUS.rejected,
} as const;

export const MANDATE_TYPE = { checkout: "CheckoutMandate", payment: "PaymentMandate" } as const;
export const MANDATE_STATE = {
  signed: "user_authorized",
  consumed: "consumed",
  verified: "verified",
  rejected: REVIEW_STATUS.rejected,
  expired: REVIEW_STATUS.expired,
} as const;

export const ORDER_COMPLETED = "completed";
export const WALLET_VIEW = { review: "Review & approve", vault: "Mandate vault" } as const;
export const MANDATE_FILTER = { all: "All", signed: "Signed", paid: "Paid" } as const;
export const DECISION_REJECTION_REASON = "User rejected the exact terms";
export const ORDER_CONFIRMED_PREFIX = "Order confirmed:";
export const ORDER_REJECTED_PREFIX = "Order rejected:";
export const CHECKOUT_REJECTED_PREFIX = "Checkout rejected.";

export const HASH_PREVIEW_LENGTH = 10;
export const ID_PREVIEW_LENGTH = 6;
export const MILLISECONDS_PER_SECOND = 1000;
export const SECONDS_PER_MINUTE = 60;
export const COUNTDOWN_DIGITS = 2;
