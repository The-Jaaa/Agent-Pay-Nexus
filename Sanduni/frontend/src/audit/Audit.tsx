/** Authenticate the Audit Console and load its trace, health, and demo views. */

import { useState } from "react";
import type { FormEvent } from "react";
import { api } from "../api";
import { ErrorBox, Skeleton } from "../components";
import { LockKeyhole, RefreshCw } from "lucide-react";
import { AUDIT_EVENT_LIMIT, AUDIT_VIEWS } from "./constants";
import { DemoControls } from "./DemoControls";
import { HealthView } from "./HealthView";
import { TraceView } from "./TraceView";
import { requestError } from "./model";
import type { AuditLogEvent, HealthSummary } from "./model";
import "./audit.css";

type View = (typeof AUDIT_VIEWS)[number];

/** Render the administrator gate and load the Audit Console after authentication. */
export function Audit({ inspector = false }: { inspector?: boolean }) {
  const [view, setView] = useState<View>(AUDIT_VIEWS[0]);
  const [tokenInput, setTokenInput] = useState("");
  // Keep the credential in page memory and send it only as a request header.
  const [token, setToken] = useState("");
  const [events, setEvents] = useState<AuditLogEvent[]>([]);
  const [health, setHealth] = useState<HealthSummary>({});
  const [checkedAt, setCheckedAt] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function refreshConsole(adminToken: string) {
    setError("");
    setLoading(true);
    const init = { headers: { "X-Admin-Token": adminToken } };
    try {
      const [timeline, status] = await Promise.all([
        api<AuditLogEvent[]>(`/audit/events?limit=${AUDIT_EVENT_LIMIT}`, init),
        api<HealthSummary>("/audit/health", init),
      ]);
      setEvents(timeline);
      setHealth(status);
      setCheckedAt(new Date().toISOString());
      setToken(adminToken);
    } catch (cause) {
      setError(requestError(cause, "Could not load the audit console."));
    } finally {
      setLoading(false);
    }
  }

  function unlock(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!tokenInput.trim()) {
      setError("Enter the demo administrator token.");
      return;
    }
    void refreshConsole(tokenInput);
    setTokenInput("");
  }

  async function runAdminAction(path: string) {
    setError("");
    try {
      await api(path, { method: "POST", headers: { "X-Admin-Token": token } });
    } catch (cause) {
      setError(requestError(cause, "Could not complete the admin action."));
      return;
    }
    await refreshConsole(token);
  }

  const open = Boolean(token) && Object.keys(health).length > 0;
  return (
    <div className="audit-module">
      {!open && (
        <form className="card audit-gate" noValidate onSubmit={unlock}>
          <div className="audit-gate-icon">
            <LockKeyhole size={24} strokeWidth={1.7} aria-hidden="true" />
          </div>
          <h2>Audit console</h2>
          {inspector && (
            <p className="helper">
              Enter the demo administrator token. It is kept only in this page's memory and sent with each
              audit request.
            </p>
          )}
          <label>
            Demo administrator token
            <input
              type="password"
              required
              value={tokenInput}
              onChange={(event) => setTokenInput(event.target.value)}
            />
          </label>
          <button className="primary" disabled={loading}>
            <LockKeyhole size={16} aria-hidden="true" />
            Open audit console
          </button>
        </form>
      )}
      <ErrorBox error={error} />
      {loading && <Skeleton />}
      {open && (
        <>
          <div className="audit-bar">
            <nav className="audit-views" aria-label="Audit Console views">
              {AUDIT_VIEWS.map((name) => (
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
            <button
              type="button"
              className="audit-secondary icon-button"
              onClick={() => refreshConsole(token)}
            >
              <RefreshCw size={15} aria-hidden="true" />
              Refresh
            </button>
          </div>
          {view === "Transaction trace" && <TraceView inspector={inspector} events={events} />}
          {view === "Health & rejections" && (
            <HealthView inspector={inspector} health={health} events={events} checkedAt={checkedAt} />
          )}
          {view === "Demo controls" && <DemoControls events={events} onAdmin={runAdminAction} />}
        </>
      )}
    </div>
  );
}
