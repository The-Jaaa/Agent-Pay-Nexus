import { useState } from "react";
import { Empty } from "../components";
import { action, ago, Chip, component, COMPONENTS, ComponentTag, download, time, tone } from "./model";
import type { Event } from "./model";
import { Check, Clock3, Download, Search, X } from "lucide-react";

type Trace = { id: string; events: Event[]; failed: boolean; latest: string };

// The API omits fractional seconds at exact seconds. Removing the UTC suffix
// keeps those timestamps before later events in the same second.
function compareTimestamps(a: string, b: string) {
  return a.replace(/Z$/, "").localeCompare(b.replace(/Z$/, ""));
}

function traces(events: Event[]): Trace[] {
  const groups = new Map<string, Event[]>();
  for (const row of events) groups.set(row.trace_id, [...(groups.get(row.trace_id) ?? []), row]);
  return [...groups.entries()]
    // Admin actions have their own trace and are shown in Demo controls instead.
    .filter(([, rows]) => rows.some(row => row.component !== "audit"))
    .map(([id, rows]) => {
      const ordered = [...rows].sort((a, b) => compareTimestamps(a.created_at, b.created_at));
      return { id, events: ordered, failed: ordered.some(row => tone(row.outcome) === "bad"), latest: ordered[ordered.length - 1].created_at };
    })
    .sort((a, b) => compareTimestamps(b.latest, a.latest));
}

function matches(trace: Trace, query: string) {
  const text = query.trim().toLowerCase();
  if (!text) return true;
  return trace.id.toLowerCase().includes(text) || trace.events.some(row =>
    [row.id, row.transaction_id ?? "", JSON.stringify(row.details ?? {})].some(value => value.toLowerCase().includes(text)));
}

export function TraceView({ events, inspector }: { events: Event[]; inspector: boolean }) {
  const [query, setQuery] = useState("");
  const [filter, setFilter] = useState("");
  const [traceId, setTraceId] = useState<string>();
  const [eventId, setEventId] = useState<string>();

  const found = traces(events).filter(trace => matches(trace, query));
  const trace = found.find(row => row.id === traceId) ?? found[0];
  const timeline = trace ? trace.events.filter(row => !filter || row.component === filter) : [];
  const selected = timeline.find(row => row.id === eventId) ?? timeline[timeline.length - 1];

  return <>
    <div className="audit-search">
      <div className="audit-search-field"><Search size={17} aria-hidden="true" /><input aria-label="Search by trace, transaction or session ID" placeholder="Search by trace, transaction or session ID"
        value={query} onChange={event => setQuery(event.target.value)} /></div>
      <div className="audit-filters" role="group" aria-label="Filter by component">
        {["", "shopping-agent", "merchant", "secure-wallet", "mock-bank"].map(name => <button key={name || "all"} type="button"
          aria-pressed={filter === name} className={filter === name ? "active" : ""} onClick={() => setFilter(name)}>
          {name ? COMPONENTS[name] : "All"}</button>)}
      </div>
    </div>
    {!trace
      ? <section className="card"><Empty text={events.length ? "No trace matches this search." : "No purchase has been traced yet."} /></section>
      : <div className="audit-trace">
        <section className="card audit-traces">
          <h2>Traces</h2><p className="helper">{found.length} found</p>
          <ul aria-label="Traces">
            {found.map(row => <li key={row.id}>
              <button type="button" className={row.id === trace.id ? "active" : ""} aria-pressed={row.id === trace.id}
                onClick={() => { setTraceId(row.id); setEventId(undefined); }}>
                <span className="row"><code>{row.id}</code><Chip tone={row.failed ? "bad" : "ok"} label={row.failed ? "Failed" : "OK"} /></span>
                <small>{row.events.length} events · {ago(row.latest)}</small>
              </button>
            </li>)}
          </ul>
        </section>
        <section className="card">
          <div className="row">
            <div><h2>Event timeline</h2><code className="helper">{trace.id}</code></div>
            <Chip tone={trace.failed ? "bad" : "ok"} label={trace.failed ? "A step failed" : "All steps passed"} />
          </div>
          <ol className="audit-timeline" aria-label="Event timeline">
            {timeline.map(row => { const state = tone(row.outcome); const Icon = state === "ok" ? Check : state === "bad" ? X : Clock3; return <li key={row.id}>
              <button type="button" className={`${state}${row.id === selected?.id ? " active" : ""}`} aria-pressed={row.id === selected?.id} onClick={() => setEventId(row.id)}>
                <span className="audit-dot" aria-hidden="true"><Icon size={13} /></span>
                <span className="audit-event"><ComponentTag name={row.component} /> <strong>{action(row.event_type)}</strong></span>
                <time dateTime={row.created_at}>{time(row.created_at)}</time>
                <span className="audit-by"><Chip tone={state} label={row.outcome} /></span>
              </button>
            </li>; })}
          </ol>
          {!timeline.length && <Empty text="No event from this component in the trace." />}
        </section>
        <aside className="audit-side">
          {selected && <section className="card">
            <div className="row"><h2>Selected event</h2><Chip tone={tone(selected.outcome)} label={selected.outcome} /></div>
            <dl>
              <div><dt>Action</dt><dd>{selected.event_type}</dd></div>
              <div><dt>Component</dt><dd>{component(selected.component)}</dd></div>
              <div><dt>Time</dt><dd>{time(selected.created_at)}</dd></div>
              <div><dt>Transaction</dt><dd>{selected.transaction_id ?? "—"}</dd></div>
              <div><dt>Event ID</dt><dd>{selected.id}</dd></div>
            </dl>
            <p className="audit-label">Details (secrets redacted)</p>
            <pre className="audit-json" tabIndex={0}>{JSON.stringify(selected.details ?? {}, null, 2)}</pre>
          </section>}
          <button type="button" className="audit-secondary wide icon-button" onClick={() => download(`${trace.id}.json`, trace.events)}><Download size={15} aria-hidden="true" />Export trace (JSON)</button>
          {inspector && <p className="audit-note">The audit log is append-only. Resets keep history, and events cannot be edited or deleted.</p>}
        </aside>
      </div>}
  </>;
}
