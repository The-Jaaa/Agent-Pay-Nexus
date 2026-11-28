import { act, renderHook, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { useProgressStream } from "./api";

/** Minimal stand-in for the browser's EventSource. */
class FakeEventSource {
  static CLOSED = 2;
  static last: FakeEventSource;
  readyState = 1;
  onerror: (() => void) | null = null;
  closed = false;
  listeners: Record<string, ((event: MessageEvent) => void)[]> = {};
  constructor(public url: string) { FakeEventSource.last = this; }
  addEventListener(name: string, fn: (event: MessageEvent) => void) { (this.listeners[name] ??= []).push(fn); }
  emit(name: string, data?: unknown) { (this.listeners[name] ?? []).forEach((fn) => fn({ data: JSON.stringify(data ?? {}) } as MessageEvent)); }
  close() { this.closed = true; this.readyState = FakeEventSource.CLOSED; }
}

const step = (name: string) => ({ step: name, message: name, created_at: "2026-11-29T00:00:00" });

beforeEach(() => {
  vi.stubGlobal("EventSource", FakeEventSource);
  vi.stubGlobal("fetch", vi.fn(async () => ({ ok: true, status: 200, json: async () => [step("catalogue_search"), step("cart_created")] })));
});
afterEach(() => vi.unstubAllGlobals());

describe("useProgressStream", () => {
  it("adds each streamed step as it arrives and stops when the purchase is completed", async () => {
    const { result } = renderHook(() => useProgressStream("session_1"));
    const source = FakeEventSource.last;
    expect(source.url).toMatch(/\/shopping\/sessions\/session_1\/events$/);
    act(() => { source.emit("open"); source.emit("progress", step("catalogue_search")); });
    expect(result.current.state).toBe("live");
    expect(result.current.steps.map((s) => s.step)).toEqual(["catalogue_search"]);
    act(() => { source.emit("progress", step("order_completed")); source.emit("end", { status: "completed" }); });
    expect(result.current.steps).toHaveLength(2);
    expect(result.current.state).toBe("ended");
    expect(result.current.status).toBe("completed");
    expect(source.closed).toBe(true);
  });

  it("retries, then falls back to refreshing every 3 seconds", async () => {
    const { result } = renderHook(() => useProgressStream("session_2"));
    const source = FakeEventSource.last;
    act(() => source.onerror?.());
    expect(result.current.state).toBe("reconnecting");
    act(() => { source.onerror?.(); source.onerror?.(); });
    expect(result.current.state).toBe("polling");
    expect(source.closed).toBe(true);
    await waitFor(() => expect(result.current.steps.map((s) => s.step)).toEqual(["catalogue_search", "cart_created"]));
  });
});
