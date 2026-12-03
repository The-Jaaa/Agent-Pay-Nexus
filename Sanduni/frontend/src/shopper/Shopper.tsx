import { useState } from "react";
import type { FormEvent } from "react";
import { api } from "../api";
import type { Product } from "../api";
import { Empty, ErrorBox, money, Status } from "../components";

type ShoppingSession = {
  id: string;
  trace_id: string;
  status: string;
  understood: { quantity: number };
  clarification?: string;
};
type Offer = Pick<Product, "name" | "price" | "currency" | "stock"> & { product_id: string };
type Progress = { step: string; message: string; created_at: string };

export function Shopper({ onWallet }: { onWallet: (id: string) => void }) {
  const [query, setQuery] = useState("wireless noise cancelling headphones");
  const [budget, setBudget] = useState("150");
  const [offers, setOffers] = useState<Offer[]>([]);
  const [session, setSession] = useState<ShoppingSession>();
  const [progress, setProgress] = useState<Progress[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function search(event: FormEvent) {
    event.preventDefault();
    setError("");
    setOffers([]);
    setProgress([]);
    setSession(undefined);
    setBusy(true);
    try {
      const next = await api<ShoppingSession>("/shopping/sessions", {
        method: "POST", body: JSON.stringify({ query, budget: Number(budget).toFixed(2) }),
      });
      setSession(next);
      if (!next.clarification) {
        setOffers(await api<Offer[]>(`/shopping/sessions/${next.id}/offers`, undefined, next.trace_id));
      }
      setProgress(await api<Progress[]>(`/shopping/sessions/${next.id}/progress`, undefined, next.trace_id));
    } catch (cause) {
      setError((cause as Error).message);
    } finally {
      setBusy(false);
    }
  }

  async function select(offer: Offer) {
    if (!session) return;
    setError("");
    setBusy(true);
    try {
      const result = await api<{ checkout_id: string }>(`/shopping/sessions/${session.id}/select`, {
        method: "POST",
        body: JSON.stringify({ product_id: offer.product_id, quantity: session.understood.quantity }),
      }, session.trace_id);
      onWallet(result.checkout_id);
    } catch (cause) {
      setError((cause as Error).message);
    } finally {
      setBusy(false);
    }
  }

  return <>
    <section className="hero-grid">
      <form className="card intent-card" onSubmit={search}>
        <span className="icon">✦</span><h2>What would you like to buy?</h2>
        <label>Purchase request<textarea required value={query} onChange={event => setQuery(event.target.value)} /></label>
        <label>Maximum budget (USD)<input required type="number" min="0.01" step="0.01" value={budget} onChange={event => setBudget(event.target.value)} /></label>
        <button className="primary" disabled={busy}>Find matching products</button>
        {session?.clarification && <p role="status">{session.clarification}</p>}
      </form>
      <section className="card">
        <h2>Shopping activity</h2>
        {session ? <>
          <div className="trace">Trace {session.trace_id}</div>
          {progress.map((row, index) => <div className="timeline" key={`${row.created_at}-${index}`}>
            <span /><div><strong>{row.step.replaceAll("_", " ")}</strong><p>{row.message}</p></div>
          </div>)}
        </> : <Empty text="Start a request to see its progress." />}
      </section>
    </section>
    <ErrorBox error={error} />
    <section>
      <h2>Matched products</h2>
      <div className="cards">
        {offers.map(offer => <article className="card product" key={offer.product_id}>
          <div className="product-art">{offer.name.slice(0, 2).toUpperCase()}</div>
          <Status value={offer.stock ? "in stock" : "out of stock"} />
          <h3>{offer.name}</h3><strong className="price">{money(offer.price)}</strong>
          <button className="primary" disabled={busy || offer.stock < (session?.understood.quantity ?? 1)}
            onClick={() => select(offer)}>Review in Secure Wallet</button>
        </article>)}
        {!offers.length && <Empty text={session && !session.clarification ? "No products matched this request." : "No search results yet."} />}
      </div>
    </section>
  </>;
}
