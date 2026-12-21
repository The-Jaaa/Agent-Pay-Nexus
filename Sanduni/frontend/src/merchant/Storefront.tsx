/** Merchant catalogue cards and current checkout price holds. */
import { useEffect, useState } from "react";
import type { Checkout } from "../api";
import { Empty, money, Skeleton } from "../components";
import {
  CataloguePaging,
  CatalogueSearch,
  CategoryChips,
  currentPage,
  useCatalogueView,
} from "./CatalogueControls";
import { CHECKOUT_HOLD_MINUTES, MILLISECONDS_PER_SECOND } from "./constants";
import {
  MerchantProductArt,
  StatusChip,
  countdown,
  isOpen,
  shortIdentifier,
  productSku,
  stockState,
} from "./model";
import type { Category, MerchantProduct } from "./model";

type Props = {
  products: MerchantProduct[];
  categories: Category[];
  checkouts: Checkout[];
  onError: (message: string) => void;
  inspector: boolean;
};

/** Show the paged catalogue and the countdown for each open checkout. */
export function Storefront({ products, categories, checkouts, onError, inspector }: Props) {
  const view = useCatalogueView(products, onError);
  const { page, items } = currentPage(view.rows, view.page);
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    const timer = window.setInterval(() => setNow(Date.now()), MILLISECONDS_PER_SECOND);
    return () => window.clearInterval(timer);
  }, []);

  const open = checkouts.filter((checkout) => isOpen(checkout, now));

  return (
    <div className="merchant-store">
      <section>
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
        <p className="merchant-label">
          {view.result ? `Results for “${view.result.query}”` : "Catalogue"} · {view.rows.length}{" "}
          {view.rows.length === 1 ? "product" : "products"}
        </p>
        {items.length ? (
          <ul className="merchant-grid" aria-label="Catalogue">
            {items.map((product) => (
              <li key={product.id} className="card merchant-product">
                <MerchantProductArt
                  name={product.name}
                  imageUrl={product.image_url}
                  category={product.category}
                />
                <div className="row">
                  <code>{productSku(product)}</code>
                  <StatusChip {...stockState(product.stock)} />
                </div>
                <h3>{product.name}</h3>
                <p>{product.description}</p>
                <div className="row">
                  <strong className="merchant-price">{money(product.price)}</strong>
                  <span className="helper">{product.currency}</span>
                </div>
              </li>
            ))}
          </ul>
        ) : (
          <Empty
            text={
              view.result || view.category ? "No product matches this search." : "The catalogue is empty."
            }
          />
        )}
        <CataloguePaging total={view.rows.length} page={page} onChange={view.setPage} />
      </section>
      <aside className="card merchant-open">
        <h2>Open checkouts</h2>
        {inspector && (
          <p className="helper">
            Prices locked for {CHECKOUT_HOLD_MINUTES} minutes, awaiting the shopper's Wallet approval.
          </p>
        )}
        {open.length ? (
          <ul className="merchant-holds" aria-label="Open checkouts">
            {open.map((checkout) => (
              <li key={checkout.id}>
                <div className="row">
                  <code>{shortIdentifier(checkout.id)}</code>
                  <StatusChip tone="warn" label={countdown(checkout.expires_at, now)} />
                </div>
                <div className="row">
                  <span>{checkout.merchant_id ?? "merchant"} · price locked</span>
                  <strong>{money(checkout.total)}</strong>
                </div>
              </li>
            ))}
          </ul>
        ) : (
          <Empty text="No checkout is holding a price right now." />
        )}
        {inspector && (
          <p className="helper">
            The merchant never sees card numbers, only signed mandates and bank results.
          </p>
        )}
      </aside>
    </div>
  );
}
