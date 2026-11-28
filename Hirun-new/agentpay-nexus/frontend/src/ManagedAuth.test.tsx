import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

describe("Choreo managed sign-in", () => {
  afterEach(() => { cleanup(); vi.resetModules(); delete window.configs; });

  it("shows the sign-in screen when managed auth is on and there is no session", async () => {
    window.configs = { managedAuth: true, apiUrl: "/choreo-apis/agentpay/api/v1" };
    vi.stubGlobal("fetch", vi.fn(async () => ({ ok: false, status: 401, json: async () => ({}) })));
    const { default: App } = await import("./App");
    render(<App />);
    expect(await screen.findByRole("heading", { name: "Sign in to AgentPay Nexus" })).toBeInTheDocument();
  });

  it("goes straight to the identity screen once signed in", async () => {
    window.configs = { managedAuth: true };
    vi.stubGlobal("fetch", vi.fn(async (url: string) => ({ ok: true, status: 200, json: async () => (url === "/auth/userinfo" ? { email: "shopper@example.com" } : []) })));
    const { default: App } = await import("./App");
    render(<App />);
    expect(await screen.findByRole("heading", { name: "Choose a demo identity" })).toBeInTheDocument();
  });

  it("uses the API URL from the runtime config", async () => {
    window.configs = { apiUrl: "/choreo-apis/agentpay/api/v1/" };
    const { API_BASE } = await import("./api");
    expect(API_BASE).toBe("/choreo-apis/agentpay/api/v1");
  });
});
