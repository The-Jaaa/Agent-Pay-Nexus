/** Merchant inventory, checkout summaries, and completed order history. */
import { useState } from "react";
import type { Checkout, Product } from "../api";
import { Empty, money, Skeleton } from "../components";
import {
  CataloguePaging,
  CatalogueSearch,
  CategoryChips,
  currentPage,
  useCatalogueView,
} from "./CatalogueControls";
import { LOW_STOCK_THRESHOLD, ORDER_COMPLETED } from "./constants";
import {
  relativeTime,
  MerchantProductArt,
  checkoutState,
  StatusChip,
  isOpen,
  shortIdentifier,
  productSku,
  stockState,
} from "./model";
import type { Category, MerchantProduct, Order } from "./model";

const INVENTORY_FILTERS = ["All", "Low stock", "Out of stock"] as const;
const [ALL_STOCK, LOW_STOCK, OUT_OF_STOCK] = INVENTORY_FILTERS;
type Filter = (typeof INVENTORY_FILTERS)[number];

function matchesStockFilter(filter: Filter, product: Product) {
  if (filter === LOW_STOCK) return product.stock > 0 && product.stock <= LOW_STOCK_THRESHOLD;
  if (filter === OUT_OF_STOCK) return product.stock <= 0;
  return true;
}

/** Show stock, checkout, and order summaries and filter the inventory table. */
export function Inventory({
  products,
  categories,
  checkouts,
  orders,
  onError,
  inspector,
}: {
  products: MerchantProduct[];
  categories: Category[];
  checkouts: Checkout[];
  orders: Order[];
  onError: (message: string) => void;
  inspector: boolean;
}) {
  const [filter, setFilter] = useState<Filter>(ALL_STOCK);
  const view = useCatalogueView(products, onError);
  const checkoutsById = new Map(checkouts.map((checkout) => [checkout.id, checkout]));
  const open = checkouts.filter((checkout) => isOpen(checkout));
  const outOfStock = products.filter((product) => product.stock <= 0).length;
  const revenue = orders.reduce(
    (sum, order) => sum + Number(checkoutsById.get(order.checkout_id)?.total ?? 0),
    0,
  );
  const shown = view.rows.filter((product) => matchesStockFilter(filter, product));
  const { page, items } = currentPage(shown, view.page);

  return (
    <>
      <div className="merchant-metrics">
        <div className="card">
          <span>Catalogue</span>
          <strong>{products.length} products</strong>
          <small>{outOfStock} out of stock</small>
        </div>
        <div className="card">
          <span>Open checkouts</span>
          <strong>{open.length}</strong>
          <small>Awaiting shopper approval or payment</small>
        </div>
        <div className="card">
          <span>Completed orders</span>
          <strong>{orders.length}</strong>
          <small>One per approved payment</small>
        </div>
        <div className="card">
          <span>Revenue (demo)</span>
          <strong>{money(revenue)}</strong>
          <small>Simulated, from completed orders</small>
        </div>
      </div>
      <div className="merchant-split">
        <section className="card">
          <h2>Recent orders</h2>
          {orders.length ? (
            <div className="table-wrap" tabIndex={0} role="region" aria-label="Recent orders">
              <table>
                <thead>
                  <tr>
                    <th>Order</th>
                    <th>Checkout</th>
                    <th>Total</th>
                    <th>Completed</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  {orders.map((order) => {
                    const checkout = checkoutsById.get(order.checkout_id);
                    const completed = order.status === ORDER_COMPLETED;
                    return (
                      <tr key={order.id}>
                        <td>
                          <code>{shortIdentifier(order.id)}</code>
                        </td>
                        <td>
                          <code>{shortIdentifier(order.checkout_id)}</code>
                        </td>
                        <td>{checkout ? money(checkout.total) : "—"}</td>
                        <td>{relativeTime(order.completed_at)}</td>
                        <td>
                          <StatusChip
                            tone={completed ? "ok" : "idle"}
                            label={completed ? "Completed" : order.status.replaceAll("_", " ")}
                          />
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          ) : (
            <Empty text="No order has been completed yet." />
          )}
        </section>
        <section className="card">
          <h2>Checkouts</h2>
          <p className="helper">Latest first</p>
          {checkouts.length ? (
            <>
              <div className="merchant-checkout-heading" aria-hidden="true">
                <span>Checkout</span>
                <span>Total</span>
                <span>Status</span>
              </div>
              <ul className="merchant-checkouts" aria-label="Checkouts">
                {checkouts.map((checkout) => (
                  <li key={checkout.id}>
                    <code>{shortIdentifier(checkout.id)}</code>
                    <strong>{money(checkout.total)}</strong>
                    <StatusChip {...checkoutState(checkout)} />
                  </li>
                ))}
              </ul>
            </>
          ) : (
            <Empty text="No merchant checkout has been created." />
          )}
        </section>
      </div>
      <section className="card">
        <div className="row">
          <h2>Inventory</h2>
          <div className="merchant-filters" role="group" aria-label="Filter inventory">
            {INVENTORY_FILTERS.map((name) => (
              <button
                key={name}
                type="button"
                aria-pressed={filter === name}
                className={filter === name ? "active" : ""}
                onClick={() => {
                  setFilter(name);
                  view.setPage(0);
                }}
              >
                {name}
              </button>
            ))}
          </div>
        </div>
        <div className="merchant-toolbar">
          <CatalogueSearch view={view} />
          <CategoryChips
            categories={categories}
            total={products.length}
            selected={view.category}
            onSelect={view.selectCategory}
          />
        </div>
        {view.busy && <Skeleton />}
        <div className="table-wrap" tabIndex={0} role="region" aria-label="Inventory">
          <table>
            <thead>
              <tr>
                <th>Product</th>
                <th>SKU</th>
                <th>Unit price</th>
                <th>On hand</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {items.map((product) => (
                <tr key={product.id}>
                  <td>
                    <span className="merchant-cell">
                      <MerchantProductArt
                        name={product.name}
                        imageUrl={product.image_url}
                        category={product.category}
                      />
                      {product.name}
                    </span>
                  </td>
                  <td>
                    <code>{productSku(product)}</code>
                  </td>
                  <td>{money(product.price)}</td>
                  <td>{product.stock}</td>
                  <td>
                    <StatusChip {...stockState(product.stock)} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {!shown.length && <Empty text="No product matches this filter." />}
        </div>
        <CataloguePaging total={shown.length} page={page} onChange={view.setPage} />
      </section>
      {inspector && (
        <p className="merchant-note">
          Stock is reduced only when an order completes after a validated payment. Open checkouts lock the
          price, not the stock.
        </p>
      )}
    </>
  );
}
