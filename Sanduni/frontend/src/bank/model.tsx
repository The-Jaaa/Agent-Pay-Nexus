/** Mock Bank API projections and presentation helpers. */
import { CHECK_STATE, ID_SUFFIX_LENGTH, PAYMENT_OUTCOME, PAYMENT_REASON, UTC_DATE_LENGTH } from "./constants";
import { money } from "../components";

export type Account = {
  id: string;
  masked_number?: string;
  balance: string;
  limit: string;
  daily_limit: string;
  currency?: string;
  status?: string;
};
export type Decision = {
  id: string;
  checkout_id: string;
  amount: string;
  currency?: string;
  outcome: string;
  reason?: string | null;
  idempotency_key?: string;
  receipt_reference?: string | null;
  replayed?: boolean;
};
export type Debit = {
  id: string;
  transaction_id: string;
  amount: string;
  balance_after: string;
  created_at?: string;
};
export type Tone = "ok" | "warn" | "bad" | "idle";

export const REASONS: Record<string, string> = {
  [PAYMENT_REASON.INSUFFICIENT_FUNDS]: "Insufficient funds",
  [PAYMENT_REASON.PAYMENT_LIMIT_EXCEEDED]: "Over per-payment limit",
  [PAYMENT_REASON.DAILY_LIMIT_EXCEEDED]: "Over daily limit",
  [PAYMENT_REASON.ACCOUNT_INACTIVE]: "Account inactive",
  [PAYMENT_REASON.INVALID_MANDATE]: "Invalid mandate",
  [PAYMENT_REASON.MANDATE_EXPIRED]: "Mandate expired",
  [PAYMENT_REASON.MANDATE_ALREADY_USED]: "Mandate already used",
};

/** Return the display text for a reason code, with a fallback for new codes. */
export function reason(code?: string | null) {
  return code ? (REASONS[code] ?? code.replaceAll("_", " ")) : "";
}

/** Convert a Bank decision into a label and visual tone. */
export function outcome(row: Decision): { label: string; tone: Tone } {
  if (row.outcome === PAYMENT_OUTCOME.APPROVED) return { label: "Approved", tone: "ok" };
  const label = row.outcome === PAYMENT_OUTCOME.DECLINED ? "Declined" : "Rejected";
  return { label: row.reason ? `${label} · ${reason(row.reason)}` : label, tone: "bad" };
}

// The bank runs its checks in this order and stops at the first failure.
export const CHECKS: { label: string; fails: string[]; value?: (account?: Account) => string }[] = [
  {
    label: "Mandate signature, binding & expiry",
    fails: [PAYMENT_REASON.INVALID_MANDATE, PAYMENT_REASON.MANDATE_EXPIRED],
    value: () => "verified first",
  },
  {
    label: "Mandate not used before",
    fails: [PAYMENT_REASON.MANDATE_ALREADY_USED],
    value: () => "single use",
  },
  { label: "Account active", fails: [PAYMENT_REASON.ACCOUNT_INACTIVE] },
  {
    label: "Within per-payment limit",
    fails: [PAYMENT_REASON.PAYMENT_LIMIT_EXCEEDED],
    value: (account) => (account ? `≤ ${money(account.limit)}` : ""),
  },
  {
    label: "Within daily limit",
    fails: [PAYMENT_REASON.DAILY_LIMIT_EXCEEDED],
    value: (account) => (account ? `≤ ${money(account.daily_limit)}` : ""),
  },
  { label: "Sufficient balance", fails: [PAYMENT_REASON.INSUFFICIENT_FUNDS] },
];

/** Mark checks through the first failure and skip subsequent checks. */
export function checkStates(row: Decision): (typeof CHECK_STATE)[keyof typeof CHECK_STATE][] {
  const failedCheckIndex =
    row.outcome === PAYMENT_OUTCOME.APPROVED
      ? -1
      : CHECKS.findIndex((check) => check.fails.includes(row.reason ?? ""));
  return CHECKS.map((_, index) =>
    failedCheckIndex < 0 || index < failedCheckIndex
      ? CHECK_STATE.PASSED
      : index === failedCheckIndex
        ? CHECK_STATE.FAILED
        : CHECK_STATE.SKIPPED,
  );
}

/** Sum ledger amounts whose ISO timestamps match the current UTC date. */
export function spentToday(ledger: Debit[], now = new Date()) {
  const today = now.toISOString().slice(0, UTC_DATE_LENGTH);
  return ledger
    .filter((row) => row.created_at?.slice(0, UTC_DATE_LENGTH) === today)
    .reduce((sum, row) => sum + Number(row.amount), 0);
}

/** Display the final characters of an identifier after dropping its prefix. */
export function short(id: string) {
  return `#${id
    .replace(/^[a-z]+_/, "")
    .slice(-ID_SUFFIX_LENGTH)
    .toUpperCase()}`;
}

/** Render a decision label with its corresponding visual tone. */
export function Chip({ label, tone }: { label: string; tone: Tone }) {
  return <span className={`bank-chip ${tone}`}>{label}</span>;
}
