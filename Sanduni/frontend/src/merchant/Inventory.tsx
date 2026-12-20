import { useState } from "react";
import type { Checkout, Product } from "../api";
import { Empty, money, Skeleton } from "../components";
import { CataloguePaging, CatalogueSearch, CategoryChips, currentPage, useCatalogueView } from "./CatalogueControls";
import { ago, Art, checkoutState, Chip, isOpen, LOW_STOCK, short, sku, stockState } from "./model";
import type { Category, MerchantProduct, Order } from "./model";

type Filter = "All" | "Low stock" | "Out of stock";

function keep(filter: Filter, product: Product) {
  if (filter === "Low stock") return product.stock > 0 && product.stock <= LOW_STOCK;
  if (filter === "Out of stock") return product.stock <= 0;
  return true;
}

export function Inventory({ products, categories, checkouts, orders, onError, inspector }: {
  products: MerchantProduct[]; categories: Category[]; checkouts: Checkout[]; orders: Order[];
  onError: (message: string) => void; inspector: boolean;
}) {
  const [filter, setFilter] = useState<Filter>("All");
  const view = useCatalogueView(products, onError);
  const byCheckout = new Map(checkouts.map(row => [row.id, row]));
  const open = checkouts.filter(row => isOpen(row));
  const outOfStock = products.filter(row => row.stock <= 0).length;
  const revenue = orders.reduce((sum, order) => sum + Number(byCheckout.get(order.checkout_id)?.total ?? 0), 0);
  const shown = view.rows.filter(row => keep(filter, row));
  const { page, items } = currentPage(shown, view.page);

  return <>
    <div className="merchant-metrics">
      <div className="card"><span>Catalogue</span><strong>{products.length} products</strong><small>{outOfStock} out of stock</small></div>
      <div className="card"><span>Open checkouts</span><strong>{open.length}</strong><small>Awaiting shopper approval or payment</small></div>
      <div className="card"><span>Completed orders</span><strong>{orders.length}</strong><small>One per approved payment</small></div>
      <div className="card"><span>Revenue (demo)</span><strong>{money(revenue)}</strong><small>Simulated, from completed orders</small></div>
    </div>
    <div className="merchant-split">
      <section className="card">
        <h2>Recent orders</h2>
        {orders.length
          ? <div className="table-wrap" tabIndex={0} role="region" aria-label="Recent orders"><table>
            <thead><tr><th>Order</th><th>Checkout</th><th>Total</th><th>Completed</th><th>Status</th></tr></thead>
            <tbody>{orders.map(order => <tr key={order.id}>
              <td><code>{short(order.id)}</code></td><td><code>{short(order.checkout_id)}</code></td>
              <td>{byCheckout.get(order.checkout_id) ? money(byCheckout.get(order.checkout_id)!.total) : "—"}</td>
              <td>{ago(order.completed_at)}</td><td><Chip tone={order.status === "completed" ? "ok" : "idle"} label={order.status === "completed" ? "Completed" : order.status.replaceAll("_", " ")} /></td>
            </tr>)}</tbody>
          </table></div>
          : <Empty text="No order has been completed yet." />}
      </section>
      <section className="card">
        <h2>Checkouts</h2>
        <p className="helper">Latest first</p>
        {checkouts.length
          ? <><div className="merchant-checkout-heading" aria-hidden="true"><span>Checkout</span><span>Total</span><span>Status</span></div><ul className="merchant-checkouts" aria-label="Checkouts">
            {checkouts.map(row => <li key={row.id}>
              <code>{short(row.id)}</code><strong>{money(row.total)}</strong><Chip {...checkoutState(row)} />
            </li>)}
          </ul></>
          : <Empty text="No merchant checkout has been created." />}
      </section>
    </div>
    <section className="card">
      <div className="row">
        <h2>Inventory</h2>
        <div className="merchant-filters" role="group" aria-label="Filter inventory">
          {(["All", "Low stock", "Out of stock"] as Filter[]).map(name => <button key={name} type="button" aria-pressed={filter === name}
            className={filter === name ? "active" : ""} onClick={() => { setFilter(name); view.setPage(0); }}>{name}</button>)}
        </div>
      </div>
      <div className="merchant-toolbar">
        <CatalogueSearch view={view} />
        <CategoryChips categories={categories} total={products.length} selected={view.category} onSelect={view.selectCategory} />
      </div>
      {view.busy && <Skeleton />}
      <div className="table-wrap" tabIndex={0} role="region" aria-label="Inventory">
        <table>
          <thead><tr><th>Product</th><th>SKU</th><th>Unit price</th><th>On hand</th><th>Status</th></tr></thead>
          <tbody>{items.map(product => <tr key={product.id}>
            <td><span className="merchant-cell"><Art name={product.name} imageUrl={product.image_url} category={product.category} />{product.name}</span></td>
            <td><code>{sku(product)}</code></td><td>{money(product.price)}</td><td>{product.stock}</td>
            <td><Chip {...stockState(product.stock)} /></td>
          </tr>)}</tbody>
        </table>
        {!shown.length && <Empty text="No product matches this filter." />}
      </div>
      <CataloguePaging total={shown.length} page={page} onChange={view.setPage} />
    </section>
    {inspector && <p className="merchant-note">Stock is reduced only when an order completes after a validated payment. Open checkouts lock the price, not the stock.</p>}
  </>;
}
