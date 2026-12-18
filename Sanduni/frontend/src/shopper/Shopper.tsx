import { useCallback, useEffect, useRef, useState } from "react";
import { api } from "../api";
import { ErrorBox } from "../components";
import { Activity } from "./Activity";
import { Assistant } from "./Assistant";
import { loadState, saveState, settledStatus, statusFromProgress } from "./model";
import type { Offer, Progress, RequestRecord, ShopperState, ShoppingSession } from "./model";
import "./shopper.css";

type View = "Assistant" | "Activity";

export function Shopper({ onWallet, inspector = false }: { onWallet: (checkoutId: string) => void; inspector?: boolean }) {
  const [state, setState] = useState<ShopperState>(loadState);
  const latest = useRef(state);
  latest.current = state;
  const [view, setView] = useState<View>(() => loadState().currentId ? "Activity" : "Assistant");
  const [progress, setProgress] = useState<Progress[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  const current = state.requests.find(row => row.session.id === state.currentId);

  // Saved synchronously: choosing "Review & pay" switches workspace and unmounts this component at once.
  const apply = useCallback((change: (previous: ShopperState) => ShopperState) => {
    const next = change(latest.current);
    latest.current = next;
    saveState(next);
    setState(next);
  }, []);

  const update = useCallback((id: string, change: (row: RequestRecord) => RequestRecord) => {
    apply(previous => ({
      ...previous,
      requests: previous.requests.map(row => row.session.id === id ? change(row) : row),
    }));
  }, [apply]);

  const refresh = useCallback(async (record?: RequestRecord) => {
    if (!record) return;
    const { id, trace_id } = record.session;
    try {
      const rows = await api<Progress[]>(`/shopping/sessions/${id}/progress`, undefined, trace_id);
      setProgress(rows);
      update(id, row => ({ ...row, status: settledStatus(row, statusFromProgress(row.status, rows)) }));
    } catch (cause) {
      setError((cause as Error).message);
    }
  }, [update]);

  const currentId = current?.session.id;
  useEffect(() => {
    setProgress([]);
    if (current) void refresh(current);
    // Only reload when a different request becomes current.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [currentId]);

  async function submit(query: string, budget: string) {
    setError("");
    setBusy(true);
    try {
      const session = await api<ShoppingSession>("/shopping/sessions", {
        method: "POST", body: JSON.stringify({ query, budget: Number(budget).toFixed(2) }),
      });
      const offers = session.clarification ? [] : await api<Offer[]>(
        `/shopping/sessions/${session.id}/offers`, undefined, session.trace_id);
      const record: RequestRecord = { session, offers, status: session.status, createdAt: new Date().toISOString() };
      record.status = settledStatus(record, session.status);
      apply(previous => ({ requests: [record, ...previous.requests], currentId: session.id }));
    } catch (cause) {
      setError((cause as Error).message);
    } finally {
      setBusy(false);
    }
  }

  function choose(offer: Offer) {
    if (current) update(current.session.id, row => ({ ...row, selected: offer }));
  }

  async function checkout() {
    if (!current?.selected) return;
    const { session, selected } = current;
    setError("");
    setBusy(true);
    try {
      const result = await api<{ checkout_id: string }>(`/shopping/sessions/${session.id}/select`, {
        method: "POST", body: JSON.stringify({ product_id: selected.product_id, quantity: session.understood.quantity }),
      }, session.trace_id);
      update(session.id, row => ({ ...row, checkoutId: result.checkout_id, status: "awaiting_wallet_approval" }));
      onWallet(result.checkout_id);
    } catch (cause) {
      setError((cause as Error).message);
    } finally {
      setBusy(false);
    }
  }

  function open(id: string) {
    apply(previous => ({ ...previous, currentId: id }));
  }

  return <>
    <nav className="shopper-views" aria-label="Shopping Agent views">
      {(["Assistant", "Activity"] as View[]).map(name => <button key={name} type="button"
        className={view === name ? "active" : ""} aria-pressed={view === name} onClick={() => setView(name)}>{name}</button>)}
    </nav>
    <ErrorBox error={error} />
    {view === "Assistant"
      ? <Assistant inspector={inspector} requests={state.requests} current={current} busy={busy} onSubmit={submit} onChoose={choose}
          onCheckout={checkout} onWallet={onWallet} onActivity={() => setView("Activity")} />
      : <Activity requests={state.requests} current={current} progress={progress}
          onRefresh={() => refresh(current)} onOpen={open} onWallet={onWallet}
          onAssistant={() => setView("Assistant")} />}
  </>;
}
