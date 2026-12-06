import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { api } from "../api";
import type { Checkout, Product } from "../api";
import { Empty, money } from "../components";
import { Art, Chip, countdown, isOpen, short, sku, stockState } from "./model";

type Props = { products: Product[]; checkouts: Checkout[]; onError: (message: string) => void };

export function Storefront({ products, checkouts, onError }: Props) {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<Product[]>();
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    const timer = window.setInterval(() => setNow(Date.now()), 1000);
    return () => window.clearInterval(timer);
  }, []);

  // Uses the same catalogue search the Shopping Agent calls.
  async function search(event: FormEvent) {
    event.preventDefault();
    onError("");
    if (!query.trim()) {
      setResults(undefined);
      return;
    }
    try {
      setResults(await api<Product[]>(`/merchant/products?q=${encodeURIComponent(query.trim())}`));
    } catch (cause) {
      onError((cause as Error).message);
    }
  }

  const shown = results ?? products;
  const open = checkouts.filter(row => isOpen(row, now));

  return <div className="merchant-store">
    <section>
      <form className="merchant-search" role="search" onSubmit={search}>
        <input aria-label="Search catalogue" placeholder="Search catalogue" value={query} onChange={event => setQuery(event.target.value)} />
        <button className="merchant-secondary">Search</button>
        {results && <button type="button" className="merchant-link" onClick={() => { setQuery(""); setResults(undefined); }}>Clear</button>}
      </form>
      <p className="merchant-label">{results ? `Results for “${query}”` : "Catalogue"} · {shown.length} {shown.length === 1 ? "product" : "products"}</p>
      {shown.length
        ? <ul className="merchant-grid" aria-label="Catalogue">
          {shown.map(product => <li key={product.id} className="card merchant-product">
            <Art name={product.name} />
            <div className="row"><code>{sku(product)}</code><Chip {...stockState(product.stock)} /></div>
            <h3>{product.name}</h3>
            <p>{product.description}</p>
            <div className="row"><strong className="merchant-price">{money(product.price)}</strong><span className="helper">{product.currency}</span></div>
          </li>)}
        </ul>
        : <Empty text={results ? "No product matches this search." : "The catalogue is empty."} />}
    </section>
    <aside className="card merchant-open">
      <h2>Open checkouts</h2>
      <p className="helper">Prices locked for 10 minutes, awaiting the shopper's Wallet approval.</p>
      {open.length
        ? <ul className="merchant-holds" aria-label="Open checkouts">
          {open.map(row => <li key={row.id}>
            <div className="row"><code>{short(row.id)}</code><Chip tone="warn" label={countdown(row.expires_at, now)} /></div>
            <div className="row"><span>{row.merchant_id ?? "merchant"} · price locked</span><strong>{money(row.total)}</strong></div>
          </li>)}
        </ul>
        : <Empty text="No checkout is holding a price right now." />}
      <p className="helper">The merchant never sees card numbers, only signed mandates and bank results.</p>
    </aside>
  </div>;
}
