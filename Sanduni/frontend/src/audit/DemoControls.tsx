/** Display demo fixture metrics, scenario controls, and recent admin events. */

import { useEffect, useState } from "react";
import { TriangleAlert } from "lucide-react";
import { api } from "../api";
import type { Checkout, Product } from "../api";
import { ErrorBox, money } from "../components";
import {
  ADMIN_EVENT,
  ADMIN_EVENT_PREFIX,
  DEFAULT_SCENARIO,
  DEMO_PRODUCT_ID,
  PENDING_APPROVAL,
  RECENT_ADMIN_EVENT_LIMIT,
  SCENARIOS,
} from "./constants";
import { action, ago, Chip, requestError, tone } from "./model";
import type { AuditLogEvent } from "./model";

type DemoAccount = { balance: string; limit: string; daily_limit: string };

function activeScenario(events: AuditLogEvent[]) {
  const latest = events.find(
    (event) => event.event_type === ADMIN_EVENT.RESET || event.event_type === ADMIN_EVENT.SCENARIO_PREPARED,
  );
  return latest?.event_type === ADMIN_EVENT.SCENARIO_PREPARED
    ? String(latest.details?.scenario ?? DEFAULT_SCENARIO)
    : DEFAULT_SCENARIO;
}

/** Render demo metrics, scenario and reset actions, and the latest admin history. */
export function DemoControls({
  events,
  onAdmin,
}: {
  events: AuditLogEvent[];
  onAdmin: (path: string) => Promise<void>;
}) {
  const [account, setAccount] = useState<DemoAccount>();
  const [sony, setSony] = useState<Product>();
  const [openCheckoutCount, setOpenCheckoutCount] = useState(0);
  const [busy, setBusy] = useState(false);
  const [loadError, setLoadError] = useState("");

  useEffect(() => {
    const controller = new AbortController();
    const init = { signal: controller.signal };
    Promise.all([
      api<DemoAccount[]>("/bank/accounts", init),
      api<Product[]>("/merchant/products", init),
      api<Checkout[]>("/merchant/checkouts", init),
    ])
      .then(([accounts, products, checkouts]) => {
        if (controller.signal.aborted) return;
        setAccount(accounts[0]);
        setSony(products.find((product) => product.id === DEMO_PRODUCT_ID));
        setOpenCheckoutCount(
          checkouts.filter(
            (checkout) =>
              checkout.status === PENDING_APPROVAL &&
              (!checkout.expires_at || new Date(checkout.expires_at).getTime() > Date.now()),
          ).length,
        );
        setLoadError("");
      })
      .catch((cause) => {
        if (!controller.signal.aborted) setLoadError(requestError(cause, "Could not load demo data."));
      });
    return () => controller.abort();
  }, [events]);

  async function runAdminAction(path: string) {
    setBusy(true);
    try {
      await onAdmin(path);
    } finally {
      setBusy(false);
    }
  }

  const active = activeScenario(events);
  const adminEvents = events
    .filter((event) => event.event_type.startsWith(ADMIN_EVENT_PREFIX))
    .slice(0, RECENT_ADMIN_EVENT_LIMIT);

  return (
    <>
      <ErrorBox error={loadError} />
      <div className="audit-metrics">
        <div className="card">
          <span>Mock bank balance</span>
          <strong>{account ? money(account.balance) : "—"}</strong>
          <small>
            {account
              ? `Limits ${money(account.limit)} per payment · ${money(account.daily_limit)} per day`
              : ""}
          </small>
        </div>
        <div className="card">
          <span>Sony headphones stock</span>
          <strong>{sony ? `${sony.stock} units` : "0 units"}</strong>
          <small>{sony ? `Unit price ${money(sony.price)}` : "Not in the active catalogue"}</small>
        </div>
        <div className="card">
          <span>Open checkouts</span>
          <strong>{openCheckoutCount}</strong>
          <small>Awaiting approval or payment</small>
        </div>
      </div>
      <div className="audit-admin">
        <section className="card">
          <h2>Scenario presets</h2>
          <p className="helper">Load one, then run a purchase from the Shopping assistant.</p>
          <ul className="audit-scenarios" aria-label="Scenario presets">
            {SCENARIOS.map((scenario) => (
              <li key={scenario.code} className={scenario.code === active ? "active" : ""}>
                <div>
                  <strong>
                    <code>{scenario.code}</code> · {scenario.title}
                  </strong>
                  <p>{scenario.text}</p>
                </div>
                {scenario.code === active ? (
                  <Chip tone="warn" label="Active" />
                ) : (
                  <button
                    type="button"
                    className="audit-secondary"
                    disabled={busy}
                    aria-label={`Load scenario ${scenario.code}`}
                    onClick={() => runAdminAction(`/admin/scenarios/${scenario.code}`)}
                  >
                    Load
                  </button>
                )}
              </li>
            ))}
          </ul>
        </section>
        <div className="audit-side">
          <section className="card audit-reset">
            <h2>Reset</h2>
            <p className="helper">
              Clears products, carts, checkouts, mandates, payments and orders, then restores the starting
              data (scenario A). The audit log is kept.
            </p>
            <button
              type="button"
              className="danger wide"
              disabled={busy}
              onClick={() => runAdminAction("/admin/reset-all")}
            >
              <TriangleAlert size={16} aria-hidden="true" />
              Reset demo data
            </button>
          </section>
          <section className="card">
            <h2>Recent admin actions</h2>
            <p className="helper">From the audit log</p>
            <ul className="audit-recent">
              {adminEvents.map((event) => (
                <li key={event.id}>
                  <div>
                    <strong>
                      {action(event.event_type)}
                      {event.details?.scenario ? ` · ${String(event.details.scenario)}` : ""}
                    </strong>
                    <small>{ago(event.created_at)}</small>
                  </div>
                  <Chip tone={tone(event.outcome)} label={event.outcome} />
                </li>
              ))}
              {!adminEvents.length && (
                <li>
                  <small>No admin action yet.</small>
                </li>
              )}
            </ul>
          </section>
        </div>
      </div>
    </>
  );
}
