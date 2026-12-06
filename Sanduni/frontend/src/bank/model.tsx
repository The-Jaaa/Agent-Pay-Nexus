import { money } from "../components";

export type Account = { id: string; masked_number?: string; balance: string; limit: string; daily_limit: string; currency?: string; status?: string };
export type Decision = {
  id: string; checkout_id: string; amount: string; currency?: string; outcome: string; reason?: string | null;
  idempotency_key?: string; receipt_reference?: string | null; replayed?: boolean;
};
export type Debit = { id: string; transaction_id: string; amount: string; balance_after: string; created_at?: string };
export type Tone = "ok" | "warn" | "bad" | "idle";

export const REASONS: Record<string, string> = {
  insufficient_funds: "Insufficient funds",
  payment_limit_exceeded: "Over per-payment limit",
  daily_limit_exceeded: "Over daily limit",
  account_inactive: "Account inactive",
  invalid_mandate: "Invalid mandate",
  mandate_expired: "Mandate expired",
  mandate_already_used: "Mandate already used",
};

export function reason(code?: string | null) {
  return code ? REASONS[code] ?? code.replaceAll("_", " ") : "";
}

export function outcome(row: Decision): { label: string; tone: Tone } {
  if (row.outcome === "approved") return { label: "Approved", tone: "ok" };
  const label = row.outcome === "declined" ? "Declined" : "Rejected";
  return { label: row.reason ? `${label} · ${reason(row.reason)}` : label, tone: "bad" };
}

// The bank runs its checks in this order and stops at the first failure.
export const CHECKS: { label: string; fails: string[]; value?: (account?: Account) => string }[] = [
  { label: "Mandate signature, binding & expiry", fails: ["invalid_mandate", "mandate_expired"], value: () => "verified first" },
  { label: "Mandate not used before", fails: ["mandate_already_used"], value: () => "single use" },
  { label: "Account active", fails: ["account_inactive"] },
  { label: "Within per-payment limit", fails: ["payment_limit_exceeded"], value: account => account ? `≤ ${money(account.limit)}` : "" },
  { label: "Within daily limit", fails: ["daily_limit_exceeded"], value: account => account ? `≤ ${money(account.daily_limit)}` : "" },
  { label: "Sufficient balance", fails: ["insufficient_funds"] },
];

export function checkStates(row: Decision): ("passed" | "failed" | "skipped")[] {
  const failed = row.outcome === "approved" ? -1 : CHECKS.findIndex(check => check.fails.includes(row.reason ?? ""));
  return CHECKS.map((_, index) => failed < 0 || index < failed ? "passed" : index === failed ? "failed" : "skipped");
}

export function spentToday(ledger: Debit[], now = new Date()) {
  const today = now.toISOString().slice(0, 10);
  return ledger.filter(row => row.created_at?.slice(0, 10) === today).reduce((sum, row) => sum + Number(row.amount), 0);
}

export function short(id: string) {
  return `#${id.replace(/^[a-z]+_/, "").slice(-6).toUpperCase()}`;
}

export function Chip({ label, tone }: { label: string; tone: Tone }) {
  return <span className={`bank-chip ${tone}`}>{label}</span>;
}
