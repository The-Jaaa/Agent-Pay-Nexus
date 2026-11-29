import { FormEvent, useMemo, useState } from "react";
import { ArrowRight, Bot, CircleCheck, History, PackageSearch, SendHorizontal, ShieldCheck, Sparkles, TriangleAlert } from "lucide-react";
import { ApiError, Checkout, money, post, Product, relative, SessionSummary, ShoppingSession, shortId, StreamState, time, useApi, useProgressStream } from "../api";
import { handoff, useNav } from "../nav";
import { Alert, Badge, Card, Empty, KV, PageHeader, Spinner, StatusBadge, Tech, Thumb, useApp } from "../ui";

type Turn =
  | { kind: "result"; query: string; budget: number; session: ShoppingSession; followUp: boolean }
  | { kind: "unclear"; query: string; budget: number; message: string };

const SUGGESTIONS = ["Wireless noise-cancelling headphones", "Cheapest headphones under $120", "2 wireless keyboards", "Earphones for my mum"];
const SEARCHABLE = ["offers_ready", "no_matches"];

/** Follow-up chips under the latest results: the agent refines the same search. */
function followUps(session: ShoppingSession) {
  const chips: string[] = [];
  if (session.products.length) chips.push("Cheaper", "Show another one");
  const brand = session.products[0]?.name.split(" ")[0];
  if (session.products.length > 1 && brand) chips.push(`Only ${brand}`);
  if (session.constraints.max_price || session.constraints.required?.length || session.constraints.excluded?.length) chips.push("Any price");
  return chips;
}

function AgentReply({ turn, isCurrent, locked, selected, onSelect, onAsk, onBudget }: {
  turn: Extract<Turn, { kind: "result" }>; isCurrent: boolean; locked: boolean; selected: Product | null;
  onSelect: (p: Product) => void; onAsk: (text: string) => void; onBudget: (budget: number, text: string) => void;
}) {
  const { session } = turn;
  const s = session.suggestion;
  const keywords = (session.constraints.keywords ?? []).join(" · ");
  const firstLabel = session.constraints.sort === "price_low" ? "Lowest price" : session.constraints.sort === "price_high" ? "Premium pick" : "Best match";
  return (
    <>
      <p className="agent-text subtle" style={{ fontSize: 13 }}>
        {!turn.followUp && <ReaderBadge constraints={session.constraints} />}{turn.followUp ? "Refined: " : "I understood: "}{session.understood}
      </p>
      {session.products.length === 0 ? (
        <>
          <p className="agent-text">
            {s?.reason === "closest_match" ? (
              <>Nothing matching <b>{keywords}</b> fits. The closest match is <b>{s.name}</b> at {money(s.unit_price)}
                {session.quantity > 1 && <> each ({money(s.budget_needed)} for {session.quantity})</>}.</>
            ) : s?.reason === "not_sold" ? (
              <>This merchant doesn't sell <b>{keywords}</b>. It sells, for example: {s.examples.join(", ")}.</>
            ) : <>I couldn't find anything matching <b>{keywords}</b>. Try different words or a higher budget.</>}
          </p>
          {isCurrent && !locked && (
            <div className="suggestions">
              {s?.reason === "closest_match" && <button className="chip" onClick={() => onBudget(Math.ceil(s.budget_needed), session.query)}>Search again with a {money(Math.ceil(s.budget_needed))} budget</button>}
              {s?.reason === "not_sold" && s.examples.map((name) => <button key={name} className="chip" onClick={() => onAsk(name)}>{name}</button>)}
              {s?.reason === "closest_match" && session.constraints.excluded?.length ? <button className="chip" onClick={() => onAsk("Any price")}>Show all offers again</button> : null}
            </div>
          )}
        </>
      ) : (
        <>
          <p className="agent-text">
            I found {session.products.length} {session.products.length === 1 ? "item" : "items"} matching <b>{keywords}</b>
            {session.constraints.sort === "price_low" ? ", cheapest first" : session.constraints.sort === "price_high" ? ", most expensive first" : ", best match first"}.
          </p>
          <div className="stack" style={{ gap: 10 }}>
            {session.products.map((product, rank) => (
              <button key={product.id} className={`offer ${isCurrent && selected?.id === product.id ? "selected" : ""}`}
                disabled={!isCurrent || product.stock === 0 || locked}
                onClick={() => onSelect(product)} aria-pressed={isCurrent && selected?.id === product.id}>
                <Thumb productId={product.id} name={product.name} />
                <div>
                  <div className="row wrap" style={{ gap: 6, marginBottom: 4 }}>
                    {rank === 0 && <Badge tone="accent"><Sparkles />{firstLabel}</Badge>}
                    <Badge tone={product.stock > 0 ? "ok" : "bad"} dot>{product.stock > 0 ? `${product.stock} in stock` : "Out of stock"}</Badge>
                  </div>
                  <h3>{product.name}</h3>
                  <div className="cell-sub">{product.description} · {product.merchant_id}</div>
                  <Tech><div className="cell-sub mono">matched: {(product.matched ?? []).join(", ")}</div></Tech>
                </div>
                <div className="price">{money(product.price)}{session.quantity > 1 && <div className="subtle" style={{ fontSize: 12.5, fontWeight: 500 }}>× {session.quantity}</div>}</div>
              </button>
            ))}
          </div>
          {isCurrent && !locked && (
            <div className="suggestions" aria-label="Refine these results">
              {followUps(session).map((chip) => <button key={chip} className="chip" onClick={() => onAsk(chip)}>{chip}</button>)}
            </div>
          )}
        </>
      )}
    </>
  );
}

/** Shows whether Claude or the rules read the request; hover for why the rules were used when the AI was on. */
function ReaderBadge({ constraints }: { constraints: ShoppingSession["constraints"] }) {
  if (constraints.interpreter === "ai") return <span style={{ marginRight: 6 }}><Badge tone="accent"><Sparkles />Read by AI</Badge></span>;
  if (constraints.interpreter_note) return <span style={{ marginRight: 6 }} title={constraints.interpreter_note}><Badge>Rules · {constraints.interpreter_note}</Badge></span>;
  return null;
}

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
  const latest = turns[turns.length - 1];

  const show = (request: string, amount: number, session: ShoppingSession, followUp: boolean) => {
    setTurns((list) => [...list, { kind: "result", query: request, budget: amount, session, followUp }]);
    setSelected(session.products.find((p) => p.stock > 0) ?? null);
    handoff.set("session", session.id);
    setQuery("");
  };

  /** A follow-up ("cheaper", "only Sony") refines the latest search; anything else starts a new one. */
  const ask = async (text: string, event?: FormEvent, budgetOverride?: number) => {
    event?.preventDefault();
    const request = text.trim();
    const amount = budgetOverride ?? Number(budget);
    if (request.length < 2 || busy) return;
    setBusy("search");
    try {
      // Refine only while the latest results are open and the budget box is unchanged; a new budget means a fresh search.
      const canRefine = current && latest === current && budgetOverride === undefined && amount === current.budget
        && !handedOff[current.session.id] && SEARCHABLE.includes(current.session.status);
      if (canRefine) {
        const refined = await post<ShoppingSession | { refined: false }>(`/shopping/sessions/${current.session.id}/refine`, { message: request });
        if ("id" in refined) { show(request, current.budget, refined, true); return; }
      }
      if (request.length < 3) { notify("info", "Please describe the product you want."); return; }
      const session = await post<ShoppingSession>("/shopping/sessions", { query: request, budget: amount, constraints: {} });
      show(request, amount, session, false);
    } catch (e) {
      if (e instanceof ApiError && e.status === 422) {
        setTurns((list) => [...list, { kind: "unclear", query: request, budget: amount, message: e.message }]);
        setQuery("");
      } else notify("bad", (e as Error).message);
    } finally {
      setBusy(null);
    }
  };

  const searchWithBudget = (amount: number, text: string) => { setBudget(String(amount)); ask(text, undefined, amount); };

  const quantity = current?.session.quantity ?? 1;
  const reviewInWallet = async () => {
    if (!current || !selected) return;
    const existing = handedOff[current.session.id];
    if (existing) { handoff.set("checkout", existing); go("wallet-review"); return; }
    setBusy("checkout");
    try {
      const cart = await post<{ id: string }>("/merchant/carts", { session_id: current.session.id, product_id: selected.id, quantity });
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
  const total = selected ? selected.price * quantity : 0;
  const withinBudget = selected ? total <= budgetNumber : false;

  return (
    <>
      <PageHeader eyebrow="Shopping Agent · Jayalath" title="Shopping assistant"
        description="Describe what you need, then refine it: say cheaper, show another one, only a brand, or a price. The agent prepares a checkout, but only you can approve a payment, in the Secure Wallet." />
      <div className="split">
        <div className="stack">
          <Card bodyClass="card-body">
            <div className="chat" role="log" aria-live="polite" aria-label="Conversation with the shopping agent" aria-busy={busy === "search"}>
              <h2 className="sr-only">Conversation with the shopping agent</h2>
              {turns.length === 0 && (
                <div className="stack" style={{ alignItems: "flex-start" }}>
                  <div className="msg-agent">
                    <div className="agent-avatar"><Bot size={18} /></div>
                    <div>
                      <div className="agent-name">Nexus shopping agent</div>
                      <p className="agent-text">Hi! Tell me what you're looking for. You can include a price ("under $120"), an order ("cheapest") or a quantity ("2 keyboards"). I can't spend money; every purchase needs your approval in the Wallet.</p>
                      <div className="suggestions">{SUGGESTIONS.map((s) => <button key={s} className="chip" onClick={() => ask(s)}>{s}</button>)}</div>
                    </div>
                  </div>
                </div>
              )}
              {turns.map((turn, index) => (
                <div key={index} className="stack">
                  <div className="msg-user"><small>You · {turn.kind === "result" && turn.followUp ? "follow-up" : `budget ${money(turn.budget)}`}</small>{turn.query}</div>
                  <div className="msg-agent">
                    <div className="agent-avatar"><Bot size={18} /></div>
                    <div style={{ minWidth: 0, flex: 1 }}>
                      <div className="agent-name">Nexus shopping agent {turn.kind === "result" && <Tech><span className="mono subtle">{turn.session.trace_id}</span></Tech>}</div>
                      {turn.kind === "unclear" ? <p className="agent-text">{turn.message}</p> : (
                        <AgentReply turn={turn} isCurrent={turn === current && latest === current} locked={Boolean(handedOff[turn.session.id])}
                          selected={selected} onSelect={setSelected} onAsk={(text) => ask(text)} onBudget={searchWithBudget} />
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
            <textarea id="request" rows={1} placeholder={current && !handedOff[current.session.id] ? "Refine: cheaper, show another one, only Sony, under $100… or ask for something new" : "e.g. cheapest wireless headphones under $120"} value={query}
              onChange={(e) => setQuery(e.target.value)} onKeyDown={(e) => { if (e.key === "Enter" && !e.shiftKey) ask(query, e); }} />
            <label className="budget">Budget $<input aria-label="Budget in USD" type="number" min={1} value={budget} onChange={(e) => setBudget(e.target.value)} /></label>
            <button className="btn primary" disabled={busy !== null || query.trim().length < 2} aria-label="Send request"><SendHorizontal /></button>
          </form>
        </div>

        <aside className="sticky" aria-label="Checkout summary">
          <Card title="Checkout summary" icon={<ShieldCheck size={16} />}>
            {!current || !selected ? (
              <Empty icon={<PackageSearch />} title="Nothing selected yet">Pick a product from the agent's results.</Empty>
            ) : (
              <div className="stack">
                <div className="offer" style={{ cursor: "default", gridTemplateColumns: "56px 1fr" }}>
                  <Thumb productId={selected.id} name={selected.name} size={56} />
                  <div><h3>{selected.name}</h3><div className="cell-sub">Qty {quantity} · {selected.merchant_id}</div></div>
                </div>
                <Alert tone={withinBudget ? "success" : "error"}>
                  {withinBudget ? <>Within your {money(budgetNumber)} budget ({money(budgetNumber - total)} to spare)</> : <>Over your {money(budgetNumber)} budget</>}
                </Alert>
                <KV compact rows={[["Item price", quantity > 1 ? `${money(selected.price)} × ${quantity}` : money(selected.price)], ["Shipping", "Free (demo)"], ["Agent fee", "None"]]} />
                <div className="total-row"><span className="muted">Total</span><strong>{money(total)}</strong></div>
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
  checkout_mandate: "Merchant checked your approval", order_completed: "Order completed", refined: "Search refined",
  payment_approved: "Payment approved by the bank", payment_declined: "Payment declined by the bank",
};
function StreamBadge({ state }: { state: StreamState }) {
  if (state === "live") return <Badge tone="ok" dot>Live</Badge>;
  if (state === "ended") return <Badge tone="neutral" dot>Finished</Badge>;
  if (state === "reconnecting") return <Badge tone="warn" dot>Reconnecting…</Badge>;
  if (state === "polling") return <Badge tone="neutral" dot>Refreshing every 3 s</Badge>;
  return <Badge tone="neutral" dot>Connecting…</Badge>;
}

const SORT_TEXT = { relevance: "Best match first", price_low: "Cheapest first", price_high: "Premium first" } as const;

export function Activity() {
  const sessions = useApi<SessionSummary[]>("/shopping/sessions", { interval: 4000 });
  const checkouts = useApi<Checkout[]>("/merchant/checkouts", { interval: 4000 });
  const [chosen, setChosen] = useState<string | null>(handoff.get("session"));
  const sessionId = chosen && sessions.data?.some((s) => s.id === chosen) ? chosen : sessions.data?.[0]?.id ?? null;
  const session = sessions.data?.find((s) => s.id === sessionId);
  const progress = useProgressStream(sessionId);
  const liveStatus = progress.status ?? session?.status;  // the stream reports status changes before the list refresh does
  const checkoutBySession = useMemo(() => new Map((checkouts.data ?? []).map((c) => [c.session_id, c])), [checkouts.data]);
  const checkout = sessionId ? checkoutBySession.get(sessionId) : undefined;
  const understood = session?.constraints ?? checkout?.constraints ?? {};
  const keywords = (understood.keywords as string[] | undefined) ?? [];
  const maxPrice = understood.max_price ? Math.min(Number(understood.max_price), session?.budget ?? Infinity) : session?.budget;
  const quantity = Number(understood.quantity ?? 1);
  const sort = SORT_TEXT[(understood.sort as keyof typeof SORT_TEXT) ?? "relevance"] ?? SORT_TEXT.relevance;

  return (
    <>
      <PageHeader eyebrow="Shopping Agent · Jayalath" title="Shopping activity" description="Your current request, what the agent understood, and every step it took, linked by one trace ID." />
      {sessions.error && <Alert tone="error">{sessions.error}</Alert>}
      {!session ? (
        <Card><Empty icon={<History />} title="No shopping requests yet">Start one in the Shopping assistant.</Empty></Card>
      ) : (
        <div className="stack">
          <div className="split-wide">
            <Card title="Current request" subtitle={`Started ${relative(session.created_at)}`} actions={<StatusBadge status={liveStatus} />}>
              <div className="stack">
                <div className="callout" style={{ fontStyle: "italic", color: "var(--text)" }}>"{session.original_intent}"</div>
                <div className="grid cols-2">
                  <div className="card stat"><div className="label">Understood as</div><div style={{ marginTop: 8 }} className="row wrap">{(keywords.length ? keywords : ["—"]).map((k) => <Badge key={k} tone="neutral">{k}</Badge>)}</div>
                    <div className="hint">{understood.interpreter === "ai" ? "Read by AI (Claude)" : understood.interpreter_note ? `Read by rules (${understood.interpreter_note})` : "Read by rules"}</div></div>
                  <div className="card stat"><div className="label">Price limit</div><div className="value" style={{ fontSize: 20 }}>{money(maxPrice ?? session.budget)}</div>
                    <div className="hint">{understood.max_price ? `From your request; budget ${money(session.budget)}` : "Your budget"}{understood.min_price ? ` · from ${money(Number(understood.min_price))}` : ""}</div></div>
                  <div className="card stat"><div className="label">Order & quantity</div><div className="value" style={{ fontSize: 16 }}>{sort} · qty {quantity}</div>
                    <div className="hint">In-stock offers first{(understood.required as string[] | undefined)?.length ? ` · only ${(understood.required as string[]).join(" ")}` : ""}</div></div>
                  <div className="card stat"><div className="label">Payment approval</div><div className="value" style={{ fontSize: 16 }}>You, in the Wallet</div></div>
                </div>
                <Tech><KV compact rows={[["Session", <span className="mono">{session.id}</span>], ["Trace", <span className="mono">{session.trace_id}</span>]]} /></Tech>
              </div>
            </Card>
            <Card title="Agent activity" subtitle="Each step appears as it happens" actions={<StreamBadge state={progress.state} />}>
              {!progress.steps.length ? <Empty title="No activity recorded yet" /> : (
                <div className="steps" aria-live="polite">
                  {progress.steps.map((row, i) => {
                    const last = i === progress.steps.length - 1;
                    const failed = row.step === "no_matches" || row.step === "payment_declined" || row.message.includes("rejected");
                    return (
                      <div key={i} className={`step ${failed ? "failed" : last && liveStatus !== "completed" ? "current" : "done"}`}>
                        <div className="node">{failed ? <TriangleAlert /> : <CircleCheck />}</div>
                        <div>
                          <h3>{STEP_TEXT[row.step] ?? row.step}<span className="time">{time(row.created_at)}</span></h3>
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

