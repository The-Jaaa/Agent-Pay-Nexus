/** Catalogue limits, stock thresholds, and workflow values used by the Merchant views. */
export const CATALOGUE_PAGE_SIZE = 24;
export const MAX_CATALOGUE_QUERY_LENGTH = 500;
export const LOW_STOCK_THRESHOLD = 5;
export const CHECKOUT_HOLD_MINUTES = 10;
export const MILLISECONDS_PER_SECOND = 1000;
export const SECONDS_PER_MINUTE = 60;
export const MILLISECONDS_PER_MINUTE = MILLISECONDS_PER_SECOND * SECONDS_PER_MINUTE;
export const MINUTES_PER_HOUR = 60;
export const DISPLAY_TIME_DIGITS = 2;
export const SHORT_IDENTIFIER_LENGTH = 6;

export const CHECKOUT_STATUS = {
  PENDING_APPROVAL: "pending_approval",
  VERIFIED: "verified",
  COMPLETED: "completed",
  PAYMENT_REJECTED: "payment_rejected",
  REJECTED: "rejected",
  SUPERSEDED: "superseded",
  EXPIRED: "expired",
} as const;

export const ORDER_COMPLETED = "completed";
