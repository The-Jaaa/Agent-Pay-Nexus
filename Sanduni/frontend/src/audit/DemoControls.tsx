import { useCallback, useEffect, useState } from "react";
import { api } from "../api";
import type { Checkout, Product } from "../api";
import { money } from "../components";
import { action, ago, Chip, tone } from "./model";
import type { Event } from "./model";
import { TriangleAlert } from "lucide-react";

type Account = { balance: string; limit: string; daily_limit: string };

// Matches the presets in POST /api/admin/scenarios/{code}.
const SCENARIOS = [
  { code: "A", title: "Normal purchase", text: "Balance $500, limits $250 per payment and $500 per day. Everything should succeed." },
  { code: "B", title: "Insufficient funds", text: "Balance $40. The bank declines with no debit." },
  { code: "C", title: "Over per-payment limit", text: "Per-payment limit $50. The bank declines." },
  { code: "D", title: "Out of stock", text: "Sony headphones set to 0 stock. The agent can't offer them." },
  { code: "E", title: "Duplicate payment retry", text: "Pay twice with the same key: the original result comes back, no second debit." },
  { code: "F", title: "Conflicting key reuse", text: "Same key, different request: rejected and audited." },
  { code: "G", title: "Over daily limit", text: "Daily limit $100. The bank declines a payment that would exceed it." },
];

function activeScenario(events: Event[]) {
  const last = events.find(row => row.event_type === "admin.reset" || row.event_type === "admin.scenario.prepared");
  if (!last) return "A";
  return last.event_type === "admin.reset" ? "A" : String(last.details?.scenario ?? "A");
}

export function DemoControls({ events, onAdmin }: { events: Event[]; onAdmin: (path: string) => Promise<void> }) {
  const [account, setAccount] = useState<Account>();
  const [sony, setSony] = useState<Product>();
  const [open, setOpen] = useState(0);
  const [busy, setBusy] = useState(false);

  const load = useCallback(async () => {
    const [accounts, products, checkouts] = await Promise.all([
      api<Account[]>("/bank/accounts"), api<Product[]>("/merchant/products"), api<Checkout[]>("/merchant/checkouts"),
    ]);
    setAccount(accounts[0]);
    setSony(products.find(row => row.id === "product-sony"));
    setOpen(checkouts.filter(row => row.status === "pending_approval" && (!row.expires_at || new Date(row.expires_at).getTime() > Date.now())).length);
  }, []);
  useEffect(() => { load().catch(() => undefined); }, [load, events]);

  async function run(path: string) {
    setBusy(true);
    try {
      await onAdmin(path);
    } finally {
      setBusy(false);
    }
  }

  const active = activeScenario(events);
  const adminEvents = events.filter(row => row.event_type.startsWith("admin.")).slice(0, 6);

  return <>
    <div className="audit-metrics">
      <div className="card"><span>Mock bank balance</span><strong>{account ? money(account.balance) : "—"}</strong>
        <small>{account ? `Limits ${money(account.limit)} per payment · ${money(account.daily_limit)} per day` : ""}</small></div>
      <div className="card"><span>Sony headphones stock</span><strong>{sony ? `${sony.stock} units` : "0 units"}</strong>
        <small>{sony ? `Unit price ${money(sony.price)}` : "Not in the active catalogue"}</small></div>
      <div className="card"><span>Open checkouts</span><strong>{open}</strong><small>Awaiting approval or payment</small></div>
    </div>
    <div className="audit-admin">
      <section className="card">
        <h2>Scenario presets</h2>
        <p className="helper">Load one, then run a purchase from the Shopping assistant.</p>
        <ul className="audit-scenarios" aria-label="Scenario presets">
          {SCENARIOS.map(row => <li key={row.code} className={row.code === active ? "active" : ""}>
            <div><strong><code>{row.code}</code> · {row.title}</strong><p>{row.text}</p></div>
            {row.code === active
              ? <Chip tone="warn" label="Active" />
              : <button type="button" className="audit-secondary" disabled={busy} aria-label={`Load scenario ${row.code}`}
                onClick={() => run(`/admin/scenarios/${row.code}`)}>Load</button>}
          </li>)}
        </ul>
      </section>
      <div className="audit-side">
        <section className="card audit-reset">
          <h2>Reset</h2>
          <p className="helper">Clears products, carts, checkouts, mandates, payments and orders, then restores the starting data (scenario A). The audit log is kept.</p>
          <button type="button" className="danger wide" disabled={busy} onClick={() => run("/admin/reset-all")}><TriangleAlert size={16} aria-hidden="true" />Reset demo data</button>
        </section>
        <section className="card">
          <h2>Recent admin actions</h2>
          <p className="helper">From the audit log</p>
          <ul className="audit-recent">
            {adminEvents.map(row => <li key={row.id}>
              <div><strong>{action(row.event_type)}{row.details?.scenario ? ` · ${String(row.details.scenario)}` : ""}</strong><small>{ago(row.created_at)}</small></div>
              <Chip tone={tone(row.outcome)} label={row.outcome} />
            </li>)}
            {!adminEvents.length && <li><small>No admin action yet.</small></li>}
          </ul>
        </section>
      </div>
    </div>
  </>;
}
