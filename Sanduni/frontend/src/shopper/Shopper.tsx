import { useState } from "react";
import type { FormEvent } from "react";
import { api } from "../api";
import type { Product } from "../api";
import { Empty, ErrorBox, money, Status } from "../components";

export function Shopper({ onWallet }: { onWallet: () => void }) {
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
