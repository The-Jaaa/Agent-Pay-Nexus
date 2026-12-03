import { FormEvent, useCallback, useEffect, useState } from "react";
import { api, AuditEvent, Checkout, Mandate, Payment, Product } from "./api";

type Workspace = "Shopper" | "Secure Wallet" | "Merchant" | "Mock Bank" | "Audit Console";
const tabs: { name: Workspace; owner: string }[] = [
  { name: "Shopper", owner: "Jayalath J.H.P.H.K." },
  { name: "Secure Wallet", owner: "Seneviratne MVTP" },
  { name: "Merchant", owner: "Dahamsa WKMS" },
  { name: "Mock Bank", owner: "Kamburawala K.K.D.S.V." },
  { name: "Audit Console", owner: "Udeshika P S" },
];

function money(value: number) { return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(value); }
function Status({ value }: { value: string }) { const tone = /success|approved|healthy|completed|active|authorized|consumed/.test(value) ? "ok" : /fail|reject|declin|error/.test(value) ? "bad" : "warn"; return <span className={`status ${tone}`}>{value.replaceAll("_", " ")}</span>; }
function ErrorBox({ error }: { error: string }) { return error ? <div className="alert error" role="alert">{error}</div> : null; }

export default function App() {
  const [workspace, setWorkspace] = useState<Workspace>("Shopper");
  const [inspector, setInspector] = useState(false);
  return <div className="app-shell">
    <header className="topbar">
      <div className="brand"><span className="brand-mark">AP</span><div><strong>AgentPay Nexus</strong><small>Simulated AP2 reference flow</small></div></div>
      <nav aria-label="Demo workspace switcher">{tabs.map(tab => <button key={tab.name} className={workspace === tab.name ? "active" : ""} onClick={() => setWorkspace(tab.name)}>{tab.name}</button>)}</nav>
      <button className={`inspector ${inspector ? "on" : ""}`} onClick={() => setInspector(!inspector)}>Inspector {inspector ? "On" : "Off"}</button>
    </header>
    <main>
      <div className="page-heading"><div><p className="eyebrow">AUTHORIZED DEMO WORKSPACE</p><h1>{workspace}</h1><p>{tabs.find(t => t.name === workspace)?.owner}'s component · mock data only</p></div><span className="environment">LOCAL MVP</span></div>
      {workspace === "Shopper" && <Shopper onWallet={() => setWorkspace("Secure Wallet")} />}
      {workspace === "Secure Wallet" && <Wallet inspector={inspector} onBank={() => setWorkspace("Mock Bank")} />}
      {workspace === "Merchant" && <Merchant />}
      {workspace === "Mock Bank" && <Bank inspector={inspector} onMerchant={() => setWorkspace("Merchant")} />}
      {workspace === "Audit Console" && <Audit />}
    </main>
  </div>;
}

function Shopper({ onWallet }: { onWallet: () => void }) {
  const [query, setQuery] = useState("wireless noise cancelling headphones");
  const [budget, setBudget] = useState("150");
  const [products, setProducts] = useState<Product[]>([]);
  const [session, setSession] = useState<{ id: string; trace_id: string } | null>(null);
  const [progress, setProgress] = useState<{ step: string; message: string }[]>([]);
  const [error, setError] = useState("");
  const search = async (event?: FormEvent) => { event?.preventDefault(); setError(""); try { const created = await api<{id:string; trace_id:string}>("/shopping/sessions", { method: "POST", body: JSON.stringify({ query, budget: Number(budget), constraints: { category: "audio" } }) }); setSession(created); setProducts(await api<Product[]>(`/products?max_price=${budget}`)); setProgress(await api(`/shopping/sessions/${created.id}/progress`)); } catch (e) { setError((e as Error).message); } };
  const checkout = async (product: Product) => { if (!session) return; setError(""); try { const cart = await api<{id:string}>("/merchant/carts", { method: "POST", body: JSON.stringify({ session_id: session.id, product_id: product.id, quantity: 1 }) }); await api(`/merchant/checkouts/${cart.id}`, { method: "POST" }); onWallet(); } catch (e) { setError((e as Error).message); } };
  return <><section className="hero-grid"><form className="card intent-card" onSubmit={search}><span className="icon">✦</span><h2>What would you like to buy?</h2><label>Purchase request<textarea value={query} onChange={e => setQuery(e.target.value)} /></label><label>Maximum budget (USD)<input type="number" min="1" value={budget} onChange={e => setBudget(e.target.value)} /></label><button className="primary">Find matching products</button><p className="helper">A shopping request expresses intent. It does not authorize payment.</p></form><div className="card"><h2>Shopping activity</h2>{session ? <><div className="trace">Trace {session.trace_id}</div>{progress.map((row, i) => <div className="timeline" key={i}><span></span><div><strong>{row.step.replaceAll("_", " ")}</strong><p>{row.message}</p></div></div>)}</> : <Empty text="Start a request to see traceable progress." />}</div></section><ErrorBox error={error}/><section><div className="section-title"><div><h2>Matched products</h2><p>Offers come from the Merchant catalogue and respect the entered budget.</p></div></div><div className="cards">{products.map(product => <article className="card product" key={product.id}><div className="product-art">{product.name.slice(0,2).toUpperCase()}</div><Status value={product.stock ? "in stock" : "out of stock"}/><h3>{product.name}</h3><p>{product.description}</p><strong className="price">{money(product.price)}</strong><button className="primary" disabled={!product.stock} onClick={() => checkout(product)}>Review in Secure Wallet</button></article>)}{!products.length && <Empty text="No search results yet." />}</div></section></>;
}

function Wallet({ inspector, onBank }: { inspector: boolean; onBank: () => void }) {
  const [reviews, setReviews] = useState<Checkout[]>([]); const [mandates, setMandates] = useState<Mandate[]>([]); const [error, setError] = useState("");
  const load = useCallback(async () => { setReviews(await api("/wallet/reviews")); setMandates(await api("/wallet/mandates")); }, []);
  useEffect(() => { load().catch(e => setError(e.message)); }, [load]);
  const decide = async (id: string, approval: boolean) => { setError(""); try { await api(`/wallet/reviews/${id}/${approval ? "approve" : "reject"}`, { method: "POST", body: JSON.stringify(approval ? { credential_id: "credential-demo" } : { reason: "User rejected the exact terms" }) }); await load(); if (approval) onBank(); } catch (e) { setError((e as Error).message); } };
  return <><div className="notice">Trusted Surface: the shopper must review the exact item, merchant, total and expiry before approval.</div><ErrorBox error={error}/><div className="two-col"><section><h2>Purchase reviews</h2>{reviews.map(row => <article className="card review" key={row.id}><div className="row"><h3>Checkout {row.id.slice(-6)}</h3><Status value={row.approval_status}/></div><dl><div><dt>Merchant</dt><dd>{row.merchant_evidence}</dd></div><div><dt>Total</dt><dd>{money(row.total)}</dd></div><div><dt>Expires</dt><dd>{new Date(row.expires_at).toLocaleTimeString()}</dd></div></dl><div className="actions"><button className="primary" onClick={() => decide(row.id, true)}>Approve exact terms</button><button className="danger" onClick={() => decide(row.id, false)}>Reject</button></div></article>)}{!reviews.length && <Empty text="No checkout is waiting for review." />}</section><section><h2>Mandate vault</h2>{mandates.map(row => <article className="card compact" key={row.id}><div className="row"><strong>{row.type}</strong><Status value={row.status}/></div><p>Checkout {row.checkout_id.slice(-8)}</p>{inspector && <div className="inspector-data"><span>Signer role: {row.signer_role}</span><span>Key reference: {row.key_id}</span></div>}</article>)}{!mandates.length && <Empty text="Approved mandates will appear here." />}</section></div></>;
}

function Merchant() {
  const [products, setProducts] = useState<Product[]>([]); const [checkouts, setCheckouts] = useState<Checkout[]>([]); const [orders, setOrders] = useState<{id:string; checkout_id:string; status:string}[]>([]); const [payments, setPayments] = useState<Payment[]>([]); const [error, setError] = useState("");
  const load = useCallback(async () => { const [p,c,o,t] = await Promise.all([api<Product[]>("/products"), api<Checkout[]>("/merchant/checkouts"), api<{id:string; checkout_id:string; status:string}[]>("/merchant/orders"), api<Payment[]>("/bank/transactions")]); setProducts(p); setCheckouts(c); setOrders(o); setPayments(t); }, []);
  useEffect(() => { load().catch(e => setError(e.message)); }, [load]);
  const complete = async (transactionId:string) => { setError(""); try { await api("/merchant/orders/complete", {method:"POST",body:JSON.stringify({transaction_id:transactionId})}); await load(); } catch(e) { setError((e as Error).message); } };
  const orderedTransactions = new Set(orders.map(o=>o.checkout_id));
  return <><ErrorBox error={error}/><div className="metric-row"><Metric label="Active products" value={products.length}/><Metric label="Open checkouts" value={checkouts.filter(x => x.status !== "completed").length}/><Metric label="Completed orders" value={orders.length}/></div><div className="two-col"><section><h2>Inventory</h2><div className="card table-wrap"><table><thead><tr><th>Product</th><th>Price</th><th>Stock</th></tr></thead><tbody>{products.map(p => <tr key={p.id}><td>{p.name}</td><td>{money(p.price)}</td><td><Status value={p.stock ? `${p.stock} available` : "out of stock"}/></td></tr>)}</tbody></table></div></section><section><h2>Orders and checkouts</h2>{checkouts.map(c => {const payment=payments.find(p=>p.checkout_id===c.id&&p.outcome==="approved");const needsCompletion=payment&&!orderedTransactions.has(c.id);return <article className="card compact" key={c.id}><div className="row"><strong>{c.id}</strong><Status value={c.status}/></div><p>{money(c.total)} · {c.merchant_evidence}</p>{needsCompletion&&<button className="primary" onClick={()=>complete(payment.id)}>Validate payment & complete order</button>}</article>})}{!checkouts.length && <Empty text="No merchant checkout has been created." />}</section></div></>;
}

function Bank({ inspector, onMerchant }: { inspector: boolean; onMerchant: () => void }) {
  const [account, setAccount] = useState<{id:string;masked_number:string;balance:number;limit:number;status:string}|null>(null); const [mandates, setMandates] = useState<Mandate[]>([]); const [payments, setPayments] = useState<Payment[]>([]); const [ledger, setLedger] = useState<{id:string;transaction_id:string;amount:number;balance_after:number}[]>([]); const [key, setKey] = useState(() => `pay-${crypto.randomUUID()}`); const [error,setError]=useState("");
  const load = useCallback(async () => { const [a,m,p,l] = await Promise.all([api<any[]>("/bank/accounts"),api<Mandate[]>("/bank/pending-mandates"),api<Payment[]>("/bank/transactions"),api<any[]>("/bank/ledger")]); setAccount(a[0]);setMandates(m);setPayments(p);setLedger(l); },[]);
  useEffect(()=>{load().catch(e=>setError(e.message));},[load]);
  const authorize=async(m:Mandate)=>{setError("");try{const result=await api<Payment>("/bank/authorize",{method:"POST",body:JSON.stringify({payment_mandate_id:m.id,account_id:"account-demo",idempotency_key:key})});await load();if(result.outcome==="approved")onMerchant();}catch(e){setError((e as Error).message)}};
  return <><ErrorBox error={error}/><div className="metric-row"><Metric label="Available balance" value={account?money(account.balance):"—"}/><Metric label="Payment limit" value={account?money(account.limit):"—"}/><Metric label="Ledger debits" value={ledger.length}/></div><div className="two-col"><section><h2>Authorization queue</h2>{mandates.map(m=><article className="card review" key={m.id}><div className="row"><h3>Payment request</h3><Status value={m.status}/></div><p>User-authorized mandate for checkout {m.checkout_id.slice(-8)}.</p><label>Idempotency key<input value={key} onChange={e=>setKey(e.target.value)}/></label><button className="primary" onClick={()=>authorize(m)}>Run deterministic checks</button>{inspector&&<div className="inspector-data"><span>Mandate {m.id}</span><span>Signer role {m.signer_role}</span></div>}</article>)}{!mandates.length&&<Empty text="No approved payment mandate is waiting."/>}</section><section><h2>Transactions and receipts</h2>{payments.map(p=><article className="card compact" key={p.id}><div className="row"><strong>{money(p.amount)}</strong><Status value={p.outcome}/></div><p>{p.receipt_reference||p.reason||"No receipt for unsuccessful outcome"}</p>{p.replayed&&<span className="status warn">previous result returned</span>}</article>)}{!payments.length&&<Empty text="No payment decision has been recorded."/>}</section></div></>;
}

function Audit() {
  const [events,setEvents]=useState<AuditEvent[]>([]); const [health,setHealth]=useState<Record<string,{status:string;owner:string}>>({}); const [component,setComponent]=useState(""); const [error,setError]=useState("");
  const load=useCallback(async()=>{const [e,h]=await Promise.all([api<AuditEvent[]>(`/audit/events${component?`?component=${component}`:""}`),api<Record<string,{status:string;owner:string}>>("/health")]);setEvents(e);setHealth(h)},[component]);
  useEffect(()=>{load().catch(e=>setError(e.message))},[load]);
  const admin=async(action:string)=>{setError("");try{await api(action,{method:"POST",headers:{"X-Admin-Token":"agentpay-demo-admin"}});await load()}catch(e){setError((e as Error).message)}};
  return <><ErrorBox error={error}/><div className="two-col"><section><div className="section-title"><div><h2>End-to-end audit timeline</h2><p>Components submit events; Audit validates, redacts and persists them.</p></div><select aria-label="Filter component" value={component} onChange={e=>setComponent(e.target.value)}><option value="">All components</option>{Object.keys(health).map(k=><option key={k}>{k}</option>)}</select></div><div className="card table-wrap"><table><thead><tr><th>Time</th><th>Component</th><th>Event</th><th>Outcome</th></tr></thead><tbody>{events.map(e=><tr key={e.id}><td>{new Date(e.created_at).toLocaleTimeString()}</td><td>{e.component}</td><td>{e.event_type}</td><td><Status value={e.outcome}/></td></tr>)}</tbody></table>{!events.length&&<Empty text="No matching audit events."/>}</div></section><aside><h2>Service health</h2>{Object.entries(health).map(([name,value])=><article className="card compact" key={name}><div className="row"><strong>{name}</strong><Status value={value.status}/></div><p>{value.owner}</p></article>)}<div className="card admin"><h3>Authorized demo controls</h3><p>Prepare reusable fixtures or reset all component data.</p><div className="scenario-grid">{"ABCDEF".split("").map(code=><button key={code} onClick={()=>admin(`/admin/scenarios/${code}`)}>Scenario {code}</button>)}</div><button className="danger wide" onClick={()=>admin("/admin/reset-all")}>Reset all mock data</button></div></aside></div></>;
}

function Metric({label,value}:{label:string;value:string|number}){return <div className="card metric"><span>{label}</span><strong>{value}</strong></div>}
function Empty({text}:{text:string}){return <div className="empty"><span>◇</span><p>{text}</p></div>}
