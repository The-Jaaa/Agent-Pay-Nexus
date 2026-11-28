import { FormEvent, useMemo, useState } from "react";
import { ArrowRight, Bot, CircleCheck, History, PackageSearch, SendHorizontal, ShieldCheck, Sparkles, TriangleAlert } from "lucide-react";
import { ApiError, Checkout, money, post, Product, Progress, relative, SessionSummary, ShoppingSession, shortId, time, useApi } from "../api";
import { handoff, useNav } from "../nav";
import { Alert, Badge, Card, Empty, KV, PageHeader, Spinner, StatusBadge, Tech, Thumb, useApp } from "../ui";

type Turn =
  | { kind: "result"; query: string; budget: number; session: ShoppingSession }
  | { kind: "unclear"; query: string; budget: number; message: string };

const SUGGESTIONS = ["Wireless noise-cancelling headphones", "Compact mechanical keyboard", "Headphones with long battery life"];

export function Assistant() {
  const { notify } = useApp();
  const { go } = useNav();
  const [query, setQuery] = useState("");
  const [budget, setBudget] = useState("150");
  const [turns, setTurns] = useState<Turn[]>([]);
  const [selected, setSelected] = useState<Product | null>(null);
  const [busy, setBusy] = useState<"search" | "checkout" | null>(null);
  const [handedOff, setHandedOff] = useState<Record<string, string>>({});
  const current = [...turns].reverse().find((t): t is Extract<Turn, { kind: "result" }> => t.kind === "result");

  const ask = async (text: string, event?: FormEvent) => {
    event?.preventDefault();
    const request = text.trim();
    if (request.length < 3 || busy) return;
    setBusy("search");
    try {
      const session = await post<ShoppingSession>("/shopping/sessions", { query: request, budget: Number(budget), constraints: {} });
      setTurns((list) => [...list, { kind: "result", query: request, budget: Number(budget), session }]);
      setSelected(session.products.find((p) => p.stock > 0) ?? null);
      handoff.set("session", session.id);
      setQuery("");
    } catch (e) {
      if (e instanceof ApiError && e.status === 422) {
        setTurns((list) => [...list, { kind: "unclear", query: request, budget: Number(budget), message: e.message }]);
        setQuery("");
      } else notify("bad", (e as Error).message);
    } finally {
      setBusy(null);
    }
  };

  const reviewInWallet = async () => {
    if (!current || !selected) return;
    const existing = handedOff[current.session.id];
    if (existing) { handoff.set("checkout", existing); go("wallet-review"); return; }
    setBusy("checkout");
    try {
      const cart = await post<{ id: string }>("/merchant/carts", { session_id: current.session.id, product_id: selected.id, quantity: 1 });
      const checkout = await post<Checkout>(`/merchant/checkouts/${cart.id}`);
      await post(`/shopping/checkouts/${checkout.id}/mandate-contents`);
      setHandedOff((map) => ({ ...map, [current.session.id]: checkout.id }));
      handoff.set("checkout", checkout.id);
      notify("ok", "Checkout locked by the Merchant and sent to your Secure Wallet for review.");
      go("wallet-review");
    } catch (e) {
      notify("bad", (e as Error).message);
    } finally {
      setBusy(null);
    }
  };

  const budgetNumber = current?.budget ?? Number(budget);
  const withinBudget = selected ? selected.price <= budgetNumber : false;

  return (
    <>
      <PageHeader eyebrow="Shopping Agent · Jayalath" title="Shopping assistant"
        description="Describe what you need. The agent searches the merchant catalogue and prepares a checkout, but only you can approve a payment, in the Secure Wallet." />
      <div className="split">
        <div className="stack">
          <Card bodyClass="card-body">
            <div className="chat">
              {turns.length === 0 && (
                <div className="stack" style={{ alignItems: "flex-start" }}>
                  <div className="msg-agent">
                    <div className="agent-avatar"><Bot size={18} /></div>
                    <div>
                      <div className="agent-name">Nexus shopping agent</div>
                      <p className="agent-text">Hi! Tell me what you're looking for and your budget. I'll find matching items that are in stock. I can't spend money; every purchase needs your approval in the Wallet.</p>
                      <div className="suggestions">{SUGGESTIONS.map((s) => <button key={s} className="chip" onClick={() => ask(s)}>{s}</button>)}</div>
                    </div>
                  </div>
                </div>
              )}
              {turns.map((turn, index) => (
                <div key={index} className="stack">
                  <div className="msg-user"><small>You · budget {money(turn.budget)}</small>{turn.query}</div>
                  <div className="msg-agent">
                    <div className="agent-avatar"><Bot size={18} /></div>
                    <div>
                      <div className="agent-name">Nexus shopping agent {turn.kind === "result" && <Tech><span className="mono subtle">{turn.session.trace_id}</span></Tech>}</div>
                      {turn.kind === "unclear" ? (
                        <p className="agent-text">{turn.message}</p>
                      ) : turn.session.products.length === 0 ? (
                        <p className="agent-text">I couldn't find anything matching <b>{(turn.session.constraints.keywords ?? []).join(" · ")}</b> within {money(turn.budget)}. Try different words or a higher budget.</p>
                      ) : (
                        <>
                          <p className="agent-text">
                            I found {turn.session.products.length} {turn.session.products.length === 1 ? "item" : "items"} within {money(turn.budget)}, ranked by how well they match <b>{(turn.session.constraints.keywords ?? []).join(" · ")}</b>.
                          </p>
                          <div className="stack" style={{ gap: 10 }}>
                            {turn.session.products.map((product, rank) => {
                              const isCurrent = turn === current;
                              return (
                                <button key={product.id} className={`offer ${isCurrent && selected?.id === product.id ? "selected" : ""}`}
                                  disabled={!isCurrent || product.stock === 0 || Boolean(handedOff[turn.session.id])}
                                  onClick={() => setSelected(product)} aria-pressed={isCurrent && selected?.id === product.id}>
                                  <Thumb productId={product.id} name={product.name} />
                                  <div>
                                    <div className="row wrap" style={{ gap: 6, marginBottom: 4 }}>
                                      {rank === 0 && <Badge tone="accent"><Sparkles />Best match</Badge>}
                                      <Badge tone={product.stock > 0 ? "ok" : "bad"} dot>{product.stock > 0 ? `${product.stock} in stock` : "Out of stock"}</Badge>
                                    </div>
                                    <h4>{product.name}</h4>
                                    <div className="cell-sub">{product.description} · {product.merchant_id}</div>
                                  </div>
                                  <div className="price">{money(product.price)}</div>
                                </button>
                              );
                            })}
                          </div>
                        </>
                      )}
                    </div>
                  </div>
                </div>
              ))}
              {busy === "search" && <div className="row muted"><Spinner /> Searching the merchant catalogue…</div>}
            </div>
          </Card>
          <form className="composer" onSubmit={(e) => ask(query, e)}>
            <label className="sr-only" htmlFor="request">Shopping request</label>
            <textarea id="request" rows={1} placeholder="e.g. wireless noise-cancelling headphones that are in stock" value={query}
              onChange={(e) => setQuery(e.target.value)} onKeyDown={(e) => { if (e.key === "Enter" && !e.shiftKey) ask(query, e); }} />
            <label className="budget">Budget $<input aria-label="Budget in USD" type="number" min={1} value={budget} onChange={(e) => setBudget(e.target.value)} /></label>
            <button className="btn primary" disabled={busy !== null || query.trim().length < 3} aria-label="Send request"><SendHorizontal /></button>
          </form>
        </div>

        <aside className="sticky">
          <Card title="Checkout summary" icon={<ShieldCheck size={16} />}>
            {!current || !selected ? (
              <Empty icon={<PackageSearch />} title="Nothing selected yet">Pick a product from the agent's results.</Empty>
            ) : (
              <div className="stack">
                <div className="offer" style={{ cursor: "default", gridTemplateColumns: "56px 1fr" }}>
                  <Thumb productId={selected.id} name={selected.name} size={56} />
                  <div><h4>{selected.name}</h4><div className="cell-sub">Qty 1 · {selected.merchant_id}</div></div>
                </div>
                <Alert tone={withinBudget ? "success" : "error"}>
                  {withinBudget ? <>Within your {money(budgetNumber)} budget ({money(budgetNumber - selected.price)} to spare)</> : <>Over your {money(budgetNumber)} budget</>}
                </Alert>
                <KV compact rows={[["Item price", money(selected.price)], ["Shipping", "Free (demo)"], ["Agent fee", "None"]]} />
                <div className="total-row"><span className="muted">Total</span><strong>{money(selected.price)}</strong></div>
                <button className="btn primary lg block" disabled={!withinBudget || busy !== null} onClick={reviewInWallet}>
                  {busy === "checkout" ? <Spinner /> : null}
                  {handedOff[current.session.id] ? "Open in Secure Wallet" : "Review & pay in Secure Wallet"} <ArrowRight />
                </button>
                <p className="subtle" style={{ fontSize: 12.5, textAlign: "center" }}>The merchant locks the price for 10 minutes. Nothing is paid until you approve.</p>
              </div>
            )}
          </Card>
        </aside>
      </div>
    </>
  );
}

const STEP_TEXT: Record<string, string> = {
  catalogue_search: "Catalogue searched", no_matches: "No matching products", cart_created: "Item added to cart",
  checkout_created: "Checkout locked by merchant", wallet_handoff: "Sent to Secure Wallet", user_approved: "You approved the exact terms",
  checkout_mandate: "Merchant checked your approval", order_completed: "Order completed",
};

export function Activity() {
  const sessions = useApi<SessionSummary[]>("/shopping/sessions", { interval: 4000 });
  const checkouts = useApi<Checkout[]>("/merchant/checkouts", { interval: 4000 });
  const [chosen, setChosen] = useState<string | null>(handoff.get("session"));
  const sessionId = chosen && sessions.data?.some((s) => s.id === chosen) ? chosen : sessions.data?.[0]?.id ?? null;
  const session = sessions.data?.find((s) => s.id === sessionId);
  const progress = useApi<Progress[]>(sessionId ? `/shopping/sessions/${sessionId}/progress` : null, { interval: 3000 });
  const checkoutBySession = useMemo(() => new Map((checkouts.data ?? []).map((c) => [c.session_id, c])), [checkouts.data]);
  const checkout = sessionId ? checkoutBySession.get(sessionId) : undefined;
  const keywords = (checkout?.constraints.keywords as string[] | undefined) ?? [];

  return (
    <>
      <PageHeader eyebrow="Shopping Agent · Jayalath" title="Shopping activity" description="Your current request, what the agent understood, and every step it took, linked by one trace ID." />
      {sessions.error && <Alert tone="error">{sessions.error}</Alert>}
      {!session ? (
        <Card><Empty icon={<History />} title="No shopping requests yet">Start one in the Shopping assistant.</Empty></Card>
      ) : (
        <div className="stack">
          <div className="split-wide">
            <Card title="Current request" subtitle={`Started ${relative(session.created_at)}`} actions={<StatusBadge status={session.status} />}>
              <div className="stack">
                <div className="callout" style={{ fontStyle: "italic", color: "var(--text)" }}>"{session.original_intent}"</div>
                <div className="grid cols-2">
                  <div className="card stat"><div className="label">Understood as</div><div style={{ marginTop: 8 }} className="row wrap">{(keywords.length ? keywords : ["—"]).map((k) => <Badge key={k} tone="neutral">{k}</Badge>)}</div></div>
                  <div className="card stat"><div className="label">Budget limit</div><div className="value" style={{ fontSize: 20 }}>{money(session.budget)}</div></div>
                  <div className="card stat"><div className="label">Availability</div><div className="value" style={{ fontSize: 16 }}>In stock only</div></div>
                  <div className="card stat"><div className="label">Payment approval</div><div className="value" style={{ fontSize: 16 }}>You, in the Wallet</div></div>
                </div>
                <Tech><KV compact rows={[["Session", <span className="mono">{session.id}</span>], ["Trace", <span className="mono">{session.trace_id}</span>]]} /></Tech>
              </div>
            </Card>
            <Card title="Agent activity" subtitle="Live, refreshed every few seconds">
              {!progress.data?.length ? <Empty title="No activity recorded yet" /> : (
                <div className="steps">
                  {progress.data.map((row, i) => {
                    const last = i === progress.data!.length - 1;
                    const failed = row.step === "no_matches" || row.message.includes("rejected");
                    return (
                      <div key={i} className={`step ${failed ? "failed" : last && session.status !== "completed" ? "current" : "done"}`}>
                        <div className="node">{failed ? <TriangleAlert /> : <CircleCheck />}</div>
                        <div>
                          <h4>{STEP_TEXT[row.step] ?? row.step}<span className="time">{time(row.created_at)}</span></h4>
                          <p>{row.message}</p>
                        </div>
                      </div>
                    );
                  })}
                </div>
              )}
            </Card>
          </div>
          <Card title="Past requests" subtitle={`${sessions.data?.length ?? 0} recorded`} bodyClass="table-wrap">
            <table>
              <thead><tr><th>When</th><th>Request</th><th className="num">Budget</th><th>Selected item</th><th>Status</th></tr></thead>
              <tbody>
                {sessions.data!.map((row) => {
                  const c = checkoutBySession.get(row.id);
                  return (
                    <tr key={row.id} className={row.id === sessionId ? "selected" : ""} onClick={() => setChosen(row.id)} style={{ cursor: "pointer" }}>
                      <td className="subtle">{relative(row.created_at)}</td>
                      <td><div className="cell-title">{row.original_intent}</div><Tech><div className="cell-sub mono">{shortId(row.id)}</div></Tech></td>
                      <td className="num">{money(row.budget)}</td>
                      <td>{c ? <><div className="cell-title">{c.items[0]?.name}</div><div className="cell-sub">{money(c.total)} · {c.merchant_id}</div></> : <span className="subtle">—</span>}</td>
                      <td><StatusBadge status={c?.status === "completed" ? "completed" : row.status} /></td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </Card>
        </div>
      )}
    </>
  );
}

