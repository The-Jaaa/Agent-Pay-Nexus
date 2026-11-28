import { useMemo, useState } from "react";
import { Activity, Ban, Braces, CircleCheck, CircleX, Database, Download, GitBranch, HeartPulse, RotateCcw, Search, ServerCog, SlidersHorizontal } from "lucide-react";
import { Account, ADMIN_HEADERS, AUDIT_HEADERS, AuditEvent, Checkout, Health, humanize, money, post, Product, relative, time, useApi } from "../api";
import { Alert, Badge, Card, Empty, KV, PageHeader, Segmented, Spinner, Stat, StatusBadge, useApp } from "../ui";

const COMPONENT_LABEL: Record<string, string> = {
  "shopping-agent": "Shopping Agent", merchant: "Merchant", "secure-wallet": "Secure Wallet", "mock-bank": "Mock Bank", audit: "Audit", admin: "Admin",
};
const COMPONENT_TONE: Record<string, "info" | "accent" | "ok" | "warn" | "neutral"> = {
  "shopping-agent": "info", merchant: "warn", "secure-wallet": "accent", "mock-bank": "ok", audit: "neutral", admin: "neutral",
};
const FAILURE = ["failure", "rejected", "declined"];

function useAuditEvents() {
  return useApi<AuditEvent[]>("/audit/events?limit=500", { interval: 4000, headers: AUDIT_HEADERS });
}

function download(name: string, data: unknown) {
  const url = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], { type: "application/json" }));
  const a = Object.assign(document.createElement("a"), { href: url, download: name });
  a.click();
  URL.revokeObjectURL(url);
}

export function Trace() {
  const events = useAuditEvents();
  const [q, setQ] = useState("");
  const [component, setComponent] = useState("all");
  const [chosenTrace, setChosenTrace] = useState<string | null>(null);
  const [chosenEvent, setChosenEvent] = useState<string | null>(null);

  const traces = useMemo(() => {
    const map = new Map<string, AuditEvent[]>();
    (events.data ?? []).forEach((e) => map.set(e.trace_id, [...(map.get(e.trace_id) ?? []), e]));
    return [...map.entries()]
      .map(([trace, list]) => ({ trace, list: [...list].sort((a, b) => a.created_at.localeCompare(b.created_at)) }))
      .filter((t) => t.list.some((e) => e.component !== "admin"))
      .sort((a, b) => b.list[b.list.length - 1].created_at.localeCompare(a.list[a.list.length - 1].created_at));
  }, [events.data]);
  const matching = traces.filter((t) => !q || t.trace.includes(q) || t.list.some((e) => e.transaction_id?.includes(q) || e.session_id?.includes(q)));
  const current = matching.find((t) => t.trace === chosenTrace) ?? matching[0];
  const shown = (current?.list ?? []).filter((e) => component === "all" || e.component === component);
  const selected = shown.find((e) => e.id === chosenEvent) ?? shown[shown.length - 1];
  const failures = current?.list.filter((e) => FAILURE.includes(e.outcome)).length ?? 0;

  return (
    <>
      <PageHeader eyebrow="Audit & Monitoring · Udeshika" title="Transaction trace" description="Every step of a purchase across all five components, from the append-only audit log, linked by one trace ID."
        actions={current && <button className="btn" onClick={() => download(`${current.trace}.json`, current.list)}><Download />Export trace (JSON)</button>} />
      {events.error && <Alert tone="error">{events.error}</Alert>}
      <div className="card card-pad row wrap" style={{ marginBottom: 20 }}>
        <div className="input-icon" style={{ flex: 1, minWidth: 260 }}><Search /><input className="input" aria-label="Search by trace, transaction or session ID" placeholder="Search by trace, transaction or session ID" value={q} onChange={(e) => setQ(e.target.value.trim())} /></div>
        <Segmented label="Filter by component" value={component} onChange={setComponent} options={[{ value: "all", label: "All" }, ...["shopping-agent", "merchant", "secure-wallet", "mock-bank"].map((c) => ({ value: c, label: COMPONENT_LABEL[c] }))]} />
      </div>
      {events.loading ? <div className="row muted"><Spinner /> Loading audit log…</div> : !current ? (
        <Card><Empty icon={<GitBranch />} title="No traces found">Run a purchase from the Shopping assistant to create one.</Empty></Card>
      ) : (
        <div className="trace-grid">
          <Card title="Traces" subtitle={`${matching.length} found`} bodyClass="">
            <div style={{ maxHeight: 640, overflowY: "auto" }}>
              {matching.map((t) => {
                const failed = t.list.some((e) => FAILURE.includes(e.outcome));
                const done = t.list.some((e) => e.event_type === "order.completed");
                const intent = t.list.find((e) => e.event_type === "shopping.request.captured");
                return (
                  <button key={t.trace} onClick={() => { setChosenTrace(t.trace); setChosenEvent(null); }}
                    style={{ display: "block", width: "100%", textAlign: "left", padding: "12px 16px", border: 0, borderBottom: "1px solid var(--border)", background: t === current ? "var(--accent-soft)" : "transparent", cursor: "pointer" }}>
                    <div className="row between"><span className="mono" style={{ fontSize: 12 }}>{t.trace}</span>{done ? <CircleCheck size={15} className="ok-text" /> : failed ? <CircleX size={15} className="bad-text" /> : null}</div>
                    <div className="cell-sub" style={{ marginTop: 4 }}>{(intent?.details.keywords as string[] | undefined)?.join(" · ") ?? humanize(t.list[0].event_type)}</div>
                    <div className="cell-sub">{t.list.length} events · {relative(t.list[t.list.length - 1].created_at)}</div>
                  </button>
                );
              })}
            </div>
          </Card>

          <Card title="Event timeline" subtitle={<span className="mono">{current.trace}</span>} icon={<Activity size={16} />}
            actions={failures ? <Badge tone="warn">{failures} rejected step{failures > 1 ? "s" : ""}</Badge> : <Badge tone="ok">All steps passed</Badge>}>
            <div className="steps">
              {shown.map((e) => {
                const bad = FAILURE.includes(e.outcome);
                return (
                  <button key={e.id} className={`step ${bad ? "failed" : e === selected ? "current" : "done"}`} onClick={() => setChosenEvent(e.id)}
                    style={{ border: 0, background: "transparent", textAlign: "left", width: "100%", cursor: "pointer", color: "inherit", padding: "0 0 18px" }}>
                    <div className="node">{bad ? <CircleX /> : <CircleCheck />}</div>
                    <div style={{ padding: 10, margin: "-10px 0 0", borderRadius: 10, background: e === selected ? "var(--surface-2)" : "transparent" }}>
                      <h4><Badge tone={COMPONENT_TONE[e.component] ?? "neutral"}>{COMPONENT_LABEL[e.component] ?? e.component}</Badge>{humanize(e.event_type)}<span className="time">{time(e.created_at)}</span></h4>
                      <p>by <b>{e.actor_id}</b> · <StatusBadge status={e.outcome} />{e.details.reason ? <> · {String(e.details.reason).replace(/_/g, " ")}</> : null}</p>
                    </div>
                  </button>
                );
              })}
              {!shown.length && <Empty title="No events for this component" />}
            </div>
          </Card>

          <aside className="stack sticky">
            <Card title="Selected event" icon={<Braces size={16} />} actions={selected && <StatusBadge status={selected.outcome} />}>
              {!selected ? <Empty title="Select an event" /> : (
                <div className="stack">
                  <KV compact rows={[
                    ["Action", <span className="mono">{selected.event_type}</span>],
                    ["Component", COMPONENT_LABEL[selected.component] ?? selected.component],
                    ["Actor", selected.actor_id],
                    ["Time", time(selected.created_at)],
                    ["Transaction", <span className="mono">{selected.transaction_id ?? "—"}</span>],
                    ["Session", <span className="mono">{selected.session_id ?? "—"}</span>],
                    ["Event ID", <span className="mono">{selected.id}</span>],
                  ]} />
                  <div><div className="section-label">Details (secrets redacted)</div><pre className="code">{JSON.stringify(selected.details, null, 2)}</pre></div>
                </div>
              )}
            </Card>
            <Alert tone="info">The audit log is append-only. Resets keep history and events cannot be edited or deleted.</Alert>
          </aside>
        </div>
      )}
    </>
  );
}

export function HealthPage() {
  const health = useApi<Record<string, Health>>("/health", { interval: 5000 });
  const events = useAuditEvents();
  const [kind, setKind] = useState("all");
  const rejections = (events.data ?? []).filter((e) => FAILURE.includes(e.outcome));
  const kinds = [...new Set(rejections.map((e) => e.event_type))];
  const visible = rejections.filter((e) => kind === "all" || e.event_type === kind);

  return (
    <>
      <PageHeader eyebrow="Audit & Monitoring · Udeshika" title="Service health & rejections" description="Live health probes for each component, and every request the system refused, with the reason."
        actions={<button className="btn" onClick={() => download("rejections.json", rejections)}><Download />Export rejections</button>} />
      <div className="section-label">Components</div>
      <div className="grid cols-5" style={{ marginBottom: 24 }}>
        {Object.values(health.data ?? {}).map((h) => (
          <div key={h.component} className="card stat">
            <div className="label"><strong style={{ color: "var(--text)" }}>{COMPONENT_LABEL[h.component] ?? h.component}</strong><StatusBadge status={h.status} /></div>
            <div className="value" style={{ fontSize: 22 }}>{h.latency_ms}<small>ms</small></div>
            <div className="hint">{h.owner}<br />checked {time(h.checked_at)}</div>
          </div>
        ))}
        {!health.data && <div className="row muted"><Spinner /> Probing components…</div>}
      </div>
      <Card title="Rejection log" icon={<Ban size={16} />} subtitle="Each stopped before any payment or ledger change"
        actions={<select className="input" style={{ width: 240 }} aria-label="Filter by rejection type" value={kind} onChange={(e) => setKind(e.target.value)}><option value="all">All types ({rejections.length})</option>{kinds.map((k) => <option key={k} value={k}>{humanize(k)}</option>)}</select>}
        bodyClass="table-wrap">
        {!visible.length ? <Empty icon={<CircleCheck />} title="No rejections recorded" /> : (
          <table>
            <thead><tr><th>Time</th><th>Component</th><th>Event</th><th>Reason</th><th>Trace</th><th>Outcome</th></tr></thead>
            <tbody>
              {visible.map((e) => (
                <tr key={e.id}>
                  <td className="mono subtle">{time(e.created_at)}</td>
                  <td><Badge tone={COMPONENT_TONE[e.component] ?? "neutral"}>{COMPONENT_LABEL[e.component] ?? e.component}</Badge></td>
                  <td className="cell-title">{humanize(e.event_type)}</td>
                  <td className="muted">{String(e.details.reason ?? e.details.previous_outcome ?? "—").replace(/_/g, " ")}</td>
                  <td className="mono subtle">{e.trace_id}</td>
                  <td><StatusBadge status={e.outcome} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </Card>
    </>
  );
}

const SCENARIOS: { code: string; title: string; text: string }[] = [
  { code: "A", title: "Normal purchase", text: "Balance $500, limits $250 / $1,000 per day. Everything should succeed." },
  { code: "B", title: "Insufficient funds", text: "Balance $40. The bank declines with no debit." },
  { code: "C", title: "Over per-payment limit", text: "Per-payment limit $50. The bank declines." },
  { code: "D", title: "Out of stock", text: "Sony headphones set to 0 stock. The agent can't offer them." },
  { code: "E", title: "Duplicate payment retry", text: "Pay twice with the same key: the original result comes back, no second debit." },
  { code: "F", title: "Conflicting key reuse", text: "Same key, different request: rejected and audited." },
  { code: "G", title: "Over daily limit", text: "Daily limit $50. The bank declines." },
];

export function Admin() {
  const { notify } = useApp();
  const accounts = useApi<Account[]>("/bank/accounts", { interval: 4000 });
  const products = useApi<Product[]>("/products", { interval: 4000 });
  const checkouts = useApi<Checkout[]>("/merchant/checkouts", { interval: 4000 });
  const events = useAuditEvents();
  const [busy, setBusy] = useState<string | null>(null);
  const [active, setActive] = useState<string | null>(null);
  const account = accounts.data?.find((a) => a.id === "account-demo");
  const sony = products.data?.find((p) => p.id === "product-sony");
  const open = (checkouts.data ?? []).filter((c) => ["pending_approval", "approved", "mandate_verified"].includes(c.status)).length;
  const adminEvents = (events.data ?? []).filter((e) => e.component === "admin").slice(0, 6);

  const run = async (key: string, path: string, message: string) => {
    setBusy(key);
    try {
      await post(path, undefined, ADMIN_HEADERS);
      notify("ok", message);
      if (path.includes("scenarios")) setActive(key);
      if (path.includes("reset")) setActive("A");
    } catch (e) {
      notify("bad", (e as Error).message);
    } finally {
      setBusy(null);
      accounts.reload(); products.reload(); checkouts.reload(); events.reload();
    }
  };

  return (
    <>
      <PageHeader eyebrow="Shared administration" title="Demo controls" description="Reset mock data and load test scenarios. Every action is audited, and the audit history is never cleared."
        actions={<Badge tone="ok" dot>Demo environment ready</Badge>} />
      <div className="grid cols-3" style={{ marginBottom: 20 }}>
        <Stat label="Mock bank balance" icon={<Database size={16} />} value={account ? money(account.balance) : "—"} hint={account ? `Limits ${money(account.limit)} per payment · ${money(account.daily_limit)} per day` : undefined} />
        <Stat label="Sony headphones stock" icon={<ServerCog size={16} />} value={sony?.stock ?? "—"} unit="units" hint={sony ? `Unit price ${money(sony.price)}` : undefined} />
        <Stat label="Open checkouts" icon={<HeartPulse size={16} />} value={open} hint="Awaiting approval or payment" />
      </div>
      <div className="split-wide">
        <Card title="Scenario presets" icon={<SlidersHorizontal size={16} />} subtitle="Load one, then run a purchase from the Shopping assistant">
          <div className="stack" style={{ gap: 10 }}>
            {SCENARIOS.map((s) => (
              <div key={s.code} className={`card card-pad row between ${active === s.code ? "highlight" : ""}`} style={{ background: "var(--surface-2)" }}>
                <div><div className="cell-title"><span className="mono subtle">{s.code}</span> · {s.title}</div><div className="cell-sub">{s.text}</div></div>
                {active === s.code ? <Badge tone="accent">Active</Badge> : <button className="btn sm" disabled={busy !== null} onClick={() => run(s.code, `/admin/scenarios/${s.code}`, `Scenario ${s.code} loaded: ${s.title}`)}>{busy === s.code ? <Spinner /> : null}Load</button>}
              </div>
            ))}
          </div>
        </Card>
        <div className="stack">
          <Card title="Reset" icon={<RotateCcw size={16} />}>
            <p className="muted" style={{ marginBottom: 14 }}>Clears products, carts, checkouts, mandates, payments and orders, then restores the starting data (scenario A). The audit log is kept.</p>
            <button className="btn primary block" disabled={busy !== null} onClick={() => run("reset", "/admin/reset-all", "Demo data reset. Audit history kept.")}>{busy === "reset" ? <Spinner /> : <RotateCcw />}Reset demo data</button>
          </Card>
          <Card title="Recent admin actions" subtitle="From the audit log">
            {!adminEvents.length ? <Empty title="No admin actions yet" /> : (
              <KV compact rows={adminEvents.map((e) => [<span>{humanize(e.event_type)}<div className="cell-sub">{relative(e.created_at)}</div></span>, <StatusBadge status={e.outcome} />])} />
            )}
          </Card>
        </div>
      </div>
    </>
  );
}
