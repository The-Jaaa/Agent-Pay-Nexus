import { useCallback, useEffect, useState } from "react";
import type { FormEvent } from "react";
import { api } from "../api";
import { ErrorBox, Skeleton } from "../components";
import { LockKeyhole, RefreshCw } from "lucide-react";
import { DemoControls } from "./DemoControls";
import { HealthView } from "./HealthView";
import { TraceView } from "./TraceView";
import type { Event, Health } from "./model";
import "./audit.css";

type View = "Transaction trace" | "Health & rejections" | "Demo controls";

export function Audit({ inspector = false }: { inspector?: boolean }) {
  const [view, setView] = useState<View>("Transaction trace");
  const [input, setInput] = useState("");
  // Kept only in memory: the administrator types the token each time the console opens.
  const [token, setToken] = useState("");
  const [events, setEvents] = useState<Event[]>([]);
  const [health, setHealth] = useState<Health>({});
  const [checkedAt, setCheckedAt] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const load = useCallback(async () => {
    if (!token) return;
    setLoading(true);
    const init = { headers: { "X-Admin-Token": token } };
    try {
      const [timeline, status] = await Promise.all([
        api<Event[]>("/audit/events?limit=500", init), api<Health>("/audit/health", init),
      ]);
      setEvents(timeline);
      setHealth(status);
      setCheckedAt(new Date().toISOString());
    } finally { setLoading(false); }
  }, [token]);
  useEffect(() => {
    setEvents([]);
    setHealth({});
    load().catch(cause => setError(cause.message));
  }, [load]);

  const refresh = useCallback(() => {
    setError("");
    load().catch(cause => setError(cause.message));
  }, [load]);

  function unlock(event: FormEvent) {
    event.preventDefault();
    setError("");
    setToken(input);
    setInput("");
  }

  async function admin(path: string) {
    setError("");
    try {
      await api(path, { method: "POST", headers: { "X-Admin-Token": token } });
      await load();
    } catch (cause) {
      setError((cause as Error).message);
    }
  }

  const open = Boolean(token) && Object.keys(health).length > 0;
  return <div className="audit-module">
    {!open && <form className="card audit-gate" onSubmit={unlock}>
      <div className="audit-gate-icon"><LockKeyhole size={24} strokeWidth={1.7} aria-hidden="true" /></div><h2>Audit console</h2>
      {inspector && <p className="helper">Enter the demo administrator token. It is kept only in this page's memory and sent with each audit request.</p>}
      <label>Demo administrator token<input type="password" required value={input} onChange={event => setInput(event.target.value)} /></label>
      <button className="primary"><LockKeyhole size={16} aria-hidden="true" />Open audit console</button>
    </form>}
    <ErrorBox error={error} />
    {loading && <Skeleton />}
    {open && <>
      <div className="audit-bar">
        <nav className="audit-views" aria-label="Audit Console views">
          {(["Transaction trace", "Health & rejections", "Demo controls"] as View[]).map(name => <button key={name} type="button"
            className={view === name ? "active" : ""} aria-pressed={view === name} onClick={() => setView(name)}>{name}</button>)}
        </nav>
        <button type="button" className="audit-secondary icon-button" onClick={refresh}><RefreshCw size={15} aria-hidden="true" />Refresh</button>
      </div>
      {view === "Transaction trace" && <TraceView inspector={inspector} events={events} />}
      {view === "Health & rejections" && <HealthView inspector={inspector} health={health} events={events} checkedAt={checkedAt} />}
      {view === "Demo controls" && <DemoControls events={events} onAdmin={admin} />}
    </>}
  </div>;
}
