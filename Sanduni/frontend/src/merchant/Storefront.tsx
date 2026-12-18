import { useEffect, useState } from "react";
import type { Checkout } from "../api";
import { Empty, money, Skeleton } from "../components";
import { CataloguePaging, CatalogueSearch, CategoryChips, currentPage, useCatalogueView } from "./CatalogueControls";
import { Art, Chip, countdown, isOpen, short, sku, stockState } from "./model";
import type { Category, MerchantProduct } from "./model";

type Props = { products: MerchantProduct[]; categories: Category[]; checkouts: Checkout[]; onError: (message: string) => void; inspector: boolean };

export function Storefront({ products, categories, checkouts, onError, inspector }: Props) {
  const view = useCatalogueView(products, onError);
  const { page, items } = currentPage(view.rows, view.page);
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    const timer = window.setInterval(() => setNow(Date.now()), 1000);
    return () => window.clearInterval(timer);
  }, []);

  const open = checkouts.filter(row => isOpen(row, now));

  return <div className="merchant-store">
    <section>
      <div className="merchant-toolbar">
        <CatalogueSearch view={view} />
        <CategoryChips categories={categories} total={products.length} selected={view.category} onSelect={view.selectCategory} />
      </div>
      {view.busy && <Skeleton />}
      <p className="merchant-label">{view.result ? `Results for “${view.result.query}”` : "Catalogue"} · {view.rows.length} {view.rows.length === 1 ? "product" : "products"}</p>
      {items.length
        ? <ul className="merchant-grid" aria-label="Catalogue">
          {items.map(product => <li key={product.id} className="card merchant-product">
            <Art name={product.name} imageUrl={product.image_url} category={product.category} />
            <div className="row"><code>{sku(product)}</code><Chip {...stockState(product.stock)} /></div>
            <h3>{product.name}</h3>
            <p>{product.description}</p>
            <div className="row"><strong className="merchant-price">{money(product.price)}</strong><span className="helper">{product.currency}</span></div>
          </li>)}
        </ul>
        : <Empty text={view.result || view.category ? "No product matches this search." : "The catalogue is empty."} />}
      <CataloguePaging total={view.rows.length} page={page} onChange={view.setPage} />
    </section>
    <aside className="card merchant-open">
      <h2>Open checkouts</h2>
      {inspector && <p className="helper">Prices locked for 10 minutes, awaiting the shopper's Wallet approval.</p>}
      {open.length
        ? <ul className="merchant-holds" aria-label="Open checkouts">
          {open.map(row => <li key={row.id}>
            <div className="row"><code>{short(row.id)}</code><Chip tone="warn" label={countdown(row.expires_at, now)} /></div>
            <div className="row"><span>{row.merchant_id ?? "merchant"} · price locked</span><strong>{money(row.total)}</strong></div>
          </li>)}
        </ul>
        : <Empty text="No checkout is holding a price right now." />}
      {inspector && <p className="helper">The merchant never sees card numbers, only signed mandates and bank results.</p>}
    </aside>
  </div>;
}
