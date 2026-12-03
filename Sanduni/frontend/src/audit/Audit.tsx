import { useCallback, useEffect, useState } from "react";
import type { FormEvent } from "react";
import { api } from "../api";
import type { AuditEvent } from "../api";
import { Empty, ErrorBox, Status } from "../components";

type Health = Record<string, { status: string; owner: string; response_time_ms: number }>;

export function Audit() {
  const [input, setInput] = useState("");
  const [token, setToken] = useState("");
  const [events, setEvents] = useState<AuditEvent[]>([]);
  const [health, setHealth] = useState<Health>({});
  const [component, setComponent] = useState("");
  const [error, setError] = useState("");
  const load = useCallback(async () => {
    if (!token) return;
    const init = { headers: { "X-Admin-Token": token } };
    const filter = component ? `?component=${encodeURIComponent(component)}` : "";
    const [timeline, status] = await Promise.all([
      api<AuditEvent[]>(`/audit/events${filter}`, init), api<Health>("/audit/health", init),
    ]);
    setEvents(timeline);
    setHealth(status);
  }, [token, component]);
  useEffect(() => {
    setEvents([]);
    setHealth({});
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

  return <>
    <form className="card" onSubmit={unlock}>
      <label>Demo administrator token<input type="password" required value={input} onChange={event => setInput(event.target.value)} /></label>
      <button className="primary">Open audit console</button>
    </form>
    <ErrorBox error={error} />
    {!!Object.keys(health).length && <div className="two-col">
      <section>
        <h2>End-to-end audit timeline</h2>
        <select aria-label="Filter component" value={component} onChange={event => setComponent(event.target.value)}>
          <option value="">All components</option>
          {Object.keys(health).map(name => <option key={name}>{name}</option>)}
        </select>
        <div className="card table-wrap"><table>
          <thead><tr><th>Time</th><th>Component</th><th>Event</th><th>Outcome</th><th>Trace</th></tr></thead>
          <tbody>{events.map(row => <tr key={row.id}>
            <td>{new Date(row.created_at).toLocaleTimeString()}</td><td>{row.component}</td>
            <td>{row.event_type}</td><td><Status value={row.outcome} /></td><td>{row.trace_id}</td>
          </tr>)}</tbody>
        </table>{!events.length && <Empty text="No matching audit events." />}</div>
      </section>
      <aside>
        <h2>Service health</h2>
        {Object.entries(health).map(([name, value]) => <article className="card compact" key={name}>
          <div className="row"><strong>{name}</strong><Status value={value.status} /></div>
          <p>{value.owner} · {value.response_time_ms} ms</p>
        </article>)}
        <div className="card admin">
          <h3>Authorized demo controls</h3>
          <div className="scenario-grid">{"ABCDEFG".split("").map(code =>
            <button key={code} onClick={() => admin(`/admin/scenarios/${code}`)}>Scenario {code}</button>)}</div>
          <button className="danger wide" onClick={() => admin("/admin/reset-all")}>Reset all mock data</button>
        </div>
      </aside>
    </div>}
  </>;
}
