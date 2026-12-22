/** Group, search, and display correlated Audit event timelines. */

import { useState } from "react";
import { Empty } from "../components";
import { action, ago, Chip, component, ComponentTag, download, time, tone } from "./model";
import type { AuditLogEvent } from "./model";
import { AUDIT_COMPONENT, JSON_INDENT, TRACE_COMPONENTS } from "./constants";
import { Check, Clock3, Download, Search, X } from "lucide-react";

type Trace = { id: string; events: AuditLogEvent[]; failed: boolean; latest: string };

// The API omits fractional seconds at exact seconds. Removing the UTC suffix
// keeps those timestamps before later events in the same second.
function compareTimestamps(first: string, second: string) {
  return first.replace(/Z$/, "").localeCompare(second.replace(/Z$/, ""));
}

function groupTraces(events: AuditLogEvent[]): Trace[] {
  const groups = new Map<string, AuditLogEvent[]>();
  for (const event of events) {
    const group = groups.get(event.trace_id);
    if (group) group.push(event);
    else groups.set(event.trace_id, [event]);
  }
  return (
    [...groups.entries()]
      // Admin actions have their own trace and are shown in Demo controls instead.
      .filter(([, rows]) => rows.some((event) => event.component !== AUDIT_COMPONENT))
      .map(([id, rows]) => {
        const ordered = rows.sort((first, second) => compareTimestamps(first.created_at, second.created_at));
        return {
          id,
          events: ordered,
          failed: ordered.some((event) => tone(event.outcome) === "bad"),
          latest: ordered[ordered.length - 1].created_at,
        };
      })
      .sort((first, second) => compareTimestamps(second.latest, first.latest))
  );
}

function matchesSearch(trace: Trace, query: string) {
  const text = query.trim().toLowerCase();
  if (!text) return true;
  return (
    trace.id.toLowerCase().includes(text) ||
    trace.events.some((row) =>
      [row.id, row.transaction_id ?? "", JSON.stringify(row.details ?? {})].some((value) =>
        value.toLowerCase().includes(text),
      ),
    )
  );
}

/** Render searchable traces with component filters, event details, and export. */
export function TraceView({ events, inspector }: { events: AuditLogEvent[]; inspector: boolean }) {
  const [query, setQuery] = useState("");
  const [componentFilter, setComponentFilter] = useState("");
  const [traceId, setTraceId] = useState<string>();
  const [eventId, setEventId] = useState<string>();

  const found = groupTraces(events).filter((trace) => matchesSearch(trace, query));
  const trace = found.find((row) => row.id === traceId) ?? found[0];
  const timeline = trace
    ? trace.events.filter((row) => !componentFilter || row.component === componentFilter)
    : [];
  const selected = timeline.find((row) => row.id === eventId) ?? timeline.at(-1);

  return (
    <>
      <div className="audit-search">
        <div className="audit-search-field">
          <Search size={17} aria-hidden="true" />
          <input
            aria-label="Search by trace, transaction or session ID"
            placeholder="Search by trace, transaction or session ID"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
          />
        </div>
        <div className="audit-filters" role="group" aria-label="Filter by component">
          {["", ...TRACE_COMPONENTS].map((name) => (
            <button
              key={name || "all"}
              type="button"
              aria-pressed={componentFilter === name}
              className={componentFilter === name ? "active" : ""}
              onClick={() => setComponentFilter(name)}
            >
              {name ? component(name) : "All"}
            </button>
          ))}
        </div>
      </div>
      {!trace ? (
        <section className="card">
          <Empty
            text={events.length ? "No trace matches this search." : "No purchase has been traced yet."}
          />
        </section>
      ) : (
        <div className="audit-trace">
          <section className="card audit-traces">
            <h2>Traces</h2>
            <p className="helper">{found.length} found</p>
            <ul aria-label="Traces">
              {found.map((row) => (
                <li key={row.id}>
                  <button
                    type="button"
                    className={row.id === trace.id ? "active" : ""}
                    aria-pressed={row.id === trace.id}
                    onClick={() => {
                      setTraceId(row.id);
                      setEventId(undefined);
                    }}
                  >
                    <span className="row">
                      <code>{row.id}</code>
                      <Chip tone={row.failed ? "bad" : "ok"} label={row.failed ? "Failed" : "OK"} />
                    </span>
                    <small>
                      {row.events.length} events · {ago(row.latest)}
                    </small>
                  </button>
                </li>
              ))}
            </ul>
          </section>
          <section className="card">
            <div className="row">
              <div>
                <h2>Event timeline</h2>
                <code className="helper">{trace.id}</code>
              </div>
              <Chip
                tone={trace.failed ? "bad" : "ok"}
                label={trace.failed ? "A step failed" : "All steps passed"}
              />
            </div>
            <ol className="audit-timeline" aria-label="Event timeline">
              {timeline.map((row) => {
                const state = tone(row.outcome);
                const Icon = state === "ok" ? Check : state === "bad" ? X : Clock3;
                return (
                  <li key={row.id}>
                    <button
                      type="button"
                      className={`${state}${row.id === selected?.id ? " active" : ""}`}
                      aria-pressed={row.id === selected?.id}
                      onClick={() => setEventId(row.id)}
                    >
                      <span className="audit-dot" aria-hidden="true">
                        <Icon size={13} />
                      </span>
                      <span className="audit-event">
                        <ComponentTag name={row.component} /> <strong>{action(row.event_type)}</strong>
                      </span>
                      <time dateTime={row.created_at}>{time(row.created_at)}</time>
                      <span className="audit-by">
                        <Chip tone={state} label={row.outcome} />
                      </span>
                    </button>
                  </li>
                );
              })}
            </ol>
            {!timeline.length && <Empty text="No event from this component in the trace." />}
          </section>
          <aside className="audit-side">
            {selected && (
              <section className="card">
                <div className="row">
                  <h2>Selected event</h2>
                  <Chip tone={tone(selected.outcome)} label={selected.outcome} />
                </div>
                <dl>
                  <div>
                    <dt>Action</dt>
                    <dd>{selected.event_type}</dd>
                  </div>
                  <div>
                    <dt>Component</dt>
                    <dd>{component(selected.component)}</dd>
                  </div>
                  <div>
                    <dt>Time</dt>
                    <dd>{time(selected.created_at)}</dd>
                  </div>
                  <div>
                    <dt>Transaction</dt>
                    <dd>{selected.transaction_id ?? "—"}</dd>
                  </div>
                  <div>
                    <dt>Event ID</dt>
                    <dd>{selected.id}</dd>
                  </div>
                </dl>
                <p className="audit-label">Details (secrets redacted)</p>
                <pre className="audit-json" tabIndex={0}>
                  {JSON.stringify(selected.details ?? {}, null, JSON_INDENT)}
                </pre>
              </section>
            )}
            <button
              type="button"
              className="audit-secondary wide icon-button"
              onClick={() => download(`${trace.id}.json`, trace.events)}
            >
              <Download size={15} aria-hidden="true" />
              Export trace (JSON)
            </button>
            {inspector && (
              <p className="audit-note">
                The audit log is append-only. Resets keep history, and events cannot be edited or deleted.
              </p>
            )}
          </aside>
        </div>
      )}
    </>
  );
}
