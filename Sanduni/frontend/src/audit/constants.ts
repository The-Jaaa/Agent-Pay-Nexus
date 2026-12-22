/** Shared values for Audit Console views, event limits, and demo presets. */

export const AUDIT_VIEWS = ["Transaction trace", "Health & rejections", "Demo controls"] as const;
export const AUDIT_EVENT_LIMIT = 500;
export const RECENT_ADMIN_EVENT_LIMIT = 6;
export const JSON_INDENT = 2;
export const MILLISECONDS_PER_MINUTE = 60_000;
export const MINUTES_PER_HOUR = 60;

export const TRACE_COMPONENTS = ["shopping-agent", "merchant", "secure-wallet", "mock-bank"] as const;
export const AUDIT_COMPONENT = "audit";
export const ADMIN_EVENT_PREFIX = "admin.";
export const ADMIN_EVENT = {
  RESET: "admin.reset",
  PREPARE: "admin.prepare",
  SCENARIO_PREPARED: "admin.scenario.prepared",
} as const;
export const CLARIFICATION_EVENT = "shopping.request.clarification_requested";
export const PENDING_APPROVAL = "pending_approval";
export const DEMO_PRODUCT_ID = "product-sony";
export const DEFAULT_SCENARIO = "A";

// Display values match the scenario presets defined in the backend's demo_data.py.
export const SCENARIOS = [
  {
    code: DEFAULT_SCENARIO,
    title: "Normal purchase",
    text: "Balance $500, limits $250 per payment and $500 per day. Everything should succeed.",
  },
  { code: "B", title: "Insufficient funds", text: "Balance $40. The bank declines with no debit." },
  { code: "C", title: "Over per-payment limit", text: "Per-payment limit $50. The bank declines." },
  { code: "D", title: "Out of stock", text: "Sony headphones set to 0 stock. The agent can't offer them." },
  {
    code: "E",
    title: "Duplicate payment retry",
    text: "Pay twice with the same key: the original result comes back, no second debit.",
  },
  { code: "F", title: "Conflicting key reuse", text: "Same key, different request: rejected and audited." },
  {
    code: "G",
    title: "Over daily limit",
    text: "Daily limit $100. The bank declines a payment that would exceed it.",
  },
] as const;
