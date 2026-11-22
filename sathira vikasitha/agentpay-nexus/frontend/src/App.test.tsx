import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import App from "./App";

vi.stubGlobal("fetch", vi.fn(async () => ({ ok: true, json: async () => [] })));

describe("AgentPay Nexus shell", () => {
  it("shows all five owned workspaces", () => {
    render(<App />);
    for (const label of ["Shopper", "Secure Wallet", "Merchant", "Mock Bank", "Audit Console"]) {
      expect(screen.getByRole("button", { name: label })).toBeInTheDocument();
    }
  });
});
