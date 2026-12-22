/** Display service readiness and the filterable Audit rejection log. */

import { useState } from "react";
import { Empty } from "../components";
import { action, Chip, component, ComponentTag, download, isRejection, reasonOf, time, tone } from "./model";
import type { AuditLogEvent, HealthSummary } from "./model";
import { Download } from "lucide-react";

/** Render component health, filtered rejection evidence, and JSON export. */
export function HealthView({
  health,
  events,
  checkedAt,
  inspector,
}: {
  health: HealthSummary;
  events: AuditLogEvent[];
  checkedAt: string;
  inspector: boolean;
}) {
  const [typeFilter, setTypeFilter] = useState("");
  const rejections = events.filter(isRejection);
  const types = [...new Set(rejections.map((row) => row.event_type))];
  const shown = rejections.filter((row) => !typeFilter || row.event_type === typeFilter);

  return (
    <>
      <p className="audit-label">Components</p>
      <div className="audit-health" aria-label="Component health">
        {Object.entries(health).map(([name, value]) => (
          <section key={name} className="card">
            <div className="row">
              <h3>{component(name)}</h3>
              <Chip tone={tone(value.status)} label={value.status} />
            </div>
            <strong>
              {value.response_time_ms} <small>ms</small>
            </strong>
            <p>checked {time(checkedAt)}</p>
          </section>
        ))}
      </div>
      <section className="card">
        <div className="row">
          <div>
            <h2>Rejection log</h2>
            {inspector && (
              <p className="helper">Each request was stopped before any payment or ledger change</p>
            )}
          </div>
          <div className="audit-actions">
            <div className="audit-filters" role="group" aria-label="Filter rejections">
              <button
                type="button"
                aria-pressed={!typeFilter}
                className={!typeFilter ? "active" : ""}
                onClick={() => setTypeFilter("")}
              >
                All types ({rejections.length})
              </button>
              {types.map((name) => (
                <button
                  key={name}
                  type="button"
                  aria-pressed={typeFilter === name}
                  className={typeFilter === name ? "active" : ""}
                  onClick={() => setTypeFilter(name)}
                >
                  {action(name)}
                </button>
              ))}
            </div>
            <button
              type="button"
              className="audit-secondary icon-button"
              disabled={!shown.length}
              onClick={() => download("rejections.json", shown)}
            >
              <Download size={15} aria-hidden="true" />
              Export rejections
            </button>
          </div>
        </div>
        {shown.length ? (
          <div className="table-wrap" tabIndex={0} role="region" aria-label="Rejection log">
            <table>
              <thead>
                <tr>
                  <th>Time</th>
                  <th>Component</th>
                  <th>Event</th>
                  <th>Reason</th>
                  <th>Trace</th>
                  <th>Outcome</th>
                </tr>
              </thead>
              <tbody>
                {shown.map((row) => (
                  <tr key={row.id}>
                    <td>{time(row.created_at)}</td>
                    <td>
                      <ComponentTag name={row.component} />
                    </td>
                    <td>{action(row.event_type)}</td>
                    <td>{reasonOf(row)}</td>
                    <td>
                      <code>{row.trace_id}</code>
                    </td>
                    <td>
                      <Chip tone={tone(row.outcome) === "bad" ? "bad" : "warn"} label={row.outcome} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <Empty text="No request has been rejected." />
        )}
      </section>
    </>
  );
}
