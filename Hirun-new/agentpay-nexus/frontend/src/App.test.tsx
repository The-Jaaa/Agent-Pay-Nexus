import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import App from "./App";

vi.stubGlobal("fetch", vi.fn(async () => ({ ok: true, json: async () => [] })));

describe("AgentPay Nexus", () => {
  beforeEach(() => localStorage.clear());
  afterEach(() => cleanup());

  it("starts on the demo identity screen with all six participants", () => {
    render(<App />);
    expect(screen.getByRole("heading", { name: "Choose a demo identity" })).toBeInTheDocument();
    for (const role of ["Shopper", "Wallet owner", "Merchant operator", "Mock bank operator", "System auditor", "Demo administrator"]) {
      expect(screen.getByRole("heading", { name: role })).toBeInTheDocument();
    }
  });

  it("opens the shopper's assistant and shows every workspace in the sidebar", async () => {
    render(<App />);
    fireEvent.click(screen.getByRole("heading", { name: "Shopper" }).closest("button")!);
    expect(await screen.findByRole("heading", { name: "Shopping assistant" })).toBeInTheDocument();
    const nav = screen.getByRole("navigation", { name: "Workspaces" });
    for (const label of ["Assistant", "Review & approve", "Storefront", "Account & receipts", "Transaction trace", "Demo controls"]) {
      expect(nav).toHaveTextContent(label);
    }
  });

  it("offers a skip link and labelled landmarks for keyboard and screen-reader users (NFR-08)", async () => {
    render(<App />);
    fireEvent.click(screen.getByRole("heading", { name: "Shopper" }).closest("button")!);
    await screen.findByRole("heading", { name: "Shopping assistant" });
    const skip = screen.getByRole("link", { name: "Skip to main content" });
    fireEvent.click(skip);
    expect(document.activeElement).toBe(screen.getByRole("main"));
    expect(screen.getAllByRole("banner").some((el) => el.classList.contains("topbar"))).toBe(true);  // the top bar is a <header>
    expect(screen.getByRole("complementary", { name: "Sidebar" })).toBeInTheDocument();
  });

  it("switches back to the identity screen", async () => {
    render(<App />);
    fireEvent.click(screen.getByRole("heading", { name: "Demo administrator" }).closest("button")!);
    expect(await screen.findByRole("heading", { name: "Demo controls" })).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Switch identity" }));
    expect(screen.getByRole("heading", { name: "Choose a demo identity" })).toBeInTheDocument();
  });

  it("switches between dark and light themes and remembers the choice", () => {
    render(<App />);
    const html = document.documentElement;
    const start = html.dataset.theme;
    fireEvent.click(screen.getByRole("button", { name: /Switch to (light|dark) theme/ }));
    expect(html.dataset.theme).not.toBe(start);
    expect(localStorage.getItem("agentpay.theme")).toBe(html.dataset.theme);
  });
});
