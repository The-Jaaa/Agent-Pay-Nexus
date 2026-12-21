/** Shopping workspace orchestration and API calls. */

import { useCallback, useEffect, useRef, useState } from "react";
import { api } from "../api";
import { ErrorBox } from "../components";
import { Activity } from "./Activity";
import { Assistant } from "./Assistant";
import { BUDGET_DECIMAL_PLACES, SESSION_STATUS } from "./constants";
import { loadState, saveState, settledStatus, statusFromProgress } from "./model";
import type { Offer, Progress, RequestRecord, ShopperState, ShoppingSession } from "./model";
import "./shopper.css";

const VIEWS = ["Assistant", "Activity"] as const;
type View = (typeof VIEWS)[number];

function requestError(cause: unknown): string {
  return cause instanceof Error && cause.message ? cause.message : "Something went wrong. Please try again.";
}

/** Coordinate the Shopping workspace, its saved requests and Wallet handoff. */
export function Shopper({
  onWallet,
  inspector = false,
}: {
  onWallet: (checkoutId: string) => void;
  inspector?: boolean;
}) {
  const [state, setState] = useState<ShopperState>(loadState);
  const latest = useRef(state);
  const [view, setView] = useState<View>(() => (loadState().currentId ? "Activity" : "Assistant"));
  const [timeline, setTimeline] = useState<{ sessionId: string; rows: Progress[] }>();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  const current = state.requests.find((record) => record.session.id === state.currentId);
  const currentId = current?.session.id;
  const currentTrace = current?.session.trace_id;
  const progress = timeline && timeline.sessionId === currentId ? timeline.rows : [];

  // Saved synchronously: choosing "Review & pay" switches workspace and unmounts this component at once.
  const apply = useCallback((change: (previous: ShopperState) => ShopperState) => {
    const next = change(latest.current);
    latest.current = next;
    saveState(next);
    setState(next);
  }, []);

  const update = useCallback(
    (sessionId: string, change: (row: RequestRecord) => RequestRecord) => {
      apply((previous) => ({
        ...previous,
        requests: previous.requests.map((row) => (row.session.id === sessionId ? change(row) : row)),
      }));
    },
    [apply],
  );

  const refresh = useCallback(
    (sessionId?: string, traceId?: string) => {
      if (!sessionId) return;
      return api<Progress[]>(`/shopping/sessions/${sessionId}/progress`, undefined, traceId)
        .then((rows) => {
          if (latest.current.currentId === sessionId) setTimeline({ sessionId, rows });
          update(sessionId, (row) => ({
            ...row,
            status: settledStatus(row, statusFromProgress(row.status, rows)),
          }));
        })
        .catch((cause: unknown) => setError(requestError(cause)));
    },
    [update],
  );

  useEffect(() => {
    void refresh(currentId, currentTrace);
  }, [currentId, currentTrace, refresh]);

  async function submit(query: string, budget: string) {
    setError("");
    setBusy(true);
    try {
      const session = await api<ShoppingSession>("/shopping/sessions", {
        method: "POST",
        body: JSON.stringify({ query, budget: Number(budget).toFixed(BUDGET_DECIMAL_PLACES) }),
      });
      const offers = session.clarification
        ? []
        : await api<Offer[]>(`/shopping/sessions/${session.id}/offers`, undefined, session.trace_id);
      const record: RequestRecord = {
        session,
        offers,
        status: session.status,
        createdAt: new Date().toISOString(),
      };
      record.status = settledStatus(record, session.status);
      apply((previous) => ({ requests: [record, ...previous.requests], currentId: session.id }));
    } catch (cause) {
      setError(requestError(cause));
    } finally {
      setBusy(false);
    }
  }

  function choose(offer: Offer) {
    if (current) update(current.session.id, (row) => ({ ...row, selected: offer }));
  }

  async function checkout() {
    if (!current?.selected) return;
    const { session, selected } = current;
    setError("");
    setBusy(true);
    try {
      const result = await api<{ checkout_id: string }>(
        `/shopping/sessions/${session.id}/select`,
        {
          method: "POST",
          body: JSON.stringify({ product_id: selected.product_id, quantity: session.understood.quantity }),
        },
        session.trace_id,
      );
      update(session.id, (row) => ({
        ...row,
        checkoutId: result.checkout_id,
        status: SESSION_STATUS.awaitingWalletApproval,
      }));
      onWallet(result.checkout_id);
    } catch (cause) {
      setError(requestError(cause));
    } finally {
      setBusy(false);
    }
  }

  function open(sessionId: string) {
    if (currentId !== sessionId) setTimeline(undefined);
    apply((previous) => ({ ...previous, currentId: sessionId }));
  }

  return (
    <>
      <nav className="shopper-views" aria-label="Shopping Agent views">
        {VIEWS.map((name) => (
          <button
            key={name}
            type="button"
            className={view === name ? "active" : ""}
            aria-pressed={view === name}
            onClick={() => setView(name)}
          >
            {name}
          </button>
        ))}
      </nav>
      <ErrorBox error={error} />
      {view === "Assistant" ? (
        <Assistant
          inspector={inspector}
          requests={state.requests}
          current={current}
          busy={busy}
          onSubmit={submit}
          onChoose={choose}
          onCheckout={checkout}
          onWallet={onWallet}
          onActivity={() => setView("Activity")}
        />
      ) : (
        <Activity
          requests={state.requests}
          current={current}
          progress={progress}
          onRefresh={() => refresh(currentId, currentTrace)}
          onOpen={open}
          onWallet={onWallet}
          onAssistant={() => setView("Assistant")}
        />
      )}
    </>
  );
}
