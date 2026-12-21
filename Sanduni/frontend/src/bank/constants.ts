/** Stable workflow values and display limits used by the Mock Bank views. */
export const BANK_VIEWS = ["Account & receipts", "Authorization & ledger"] as const;
export const ACCOUNT_STATUS = { ACTIVE: "active" } as const;
export const PAYMENT_OUTCOME = { APPROVED: "approved", DECLINED: "declined" } as const;
export const CHECK_STATE = { PASSED: "passed", FAILED: "failed", SKIPPED: "skipped" } as const;
export const FULL_PERCENT = 100;
export const MIN_METER_MAX = 1;
export const ID_SUFFIX_LENGTH = 6;
export const UTC_DATE_LENGTH = 10;
export const PAYMENT_REASON = {
  INSUFFICIENT_FUNDS: "insufficient_funds",
  PAYMENT_LIMIT_EXCEEDED: "payment_limit_exceeded",
  DAILY_LIMIT_EXCEEDED: "daily_limit_exceeded",
  ACCOUNT_INACTIVE: "account_inactive",
  INVALID_MANDATE: "invalid_mandate",
  MANDATE_EXPIRED: "mandate_expired",
  MANDATE_ALREADY_USED: "mandate_already_used",
} as const;
