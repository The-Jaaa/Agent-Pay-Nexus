import { createContext, useContext } from "react";

export type PageId =
  | "assistant" | "activity" | "wallet-review" | "mandates" | "storefront" | "operations"
  | "bank-account" | "ledger" | "trace" | "health" | "admin";

export const NavContext = createContext<{ page: PageId; go: (page: PageId) => void }>({ page: "assistant", go: () => undefined });
export const useNav = () => useContext(NavContext);

/** Small persisted hand-off between screens (current session / checkout). */
export const handoff = {
  get: (key: "session" | "checkout") => localStorage.getItem(`agentpay.${key}`),
  set: (key: "session" | "checkout", value: string) => localStorage.setItem(`agentpay.${key}`, value),
};
