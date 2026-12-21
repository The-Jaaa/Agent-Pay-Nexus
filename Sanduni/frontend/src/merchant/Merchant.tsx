/** Load Merchant data and render the selected Merchant workspace view. */
import { useEffect, useState } from "react";
import { api } from "../api";
import type { Checkout } from "../api";
import { ErrorBox, Skeleton } from "../components";
import { Inventory } from "./Inventory";
import { Storefront } from "./Storefront";
import { requestErrorMessage } from "./model";
import type { Category, MerchantProduct, Order } from "./model";
import "./merchant.css";

const MERCHANT_VIEWS = ["Storefront", "Inventory & orders"] as const;
const [STOREFRONT] = MERCHANT_VIEWS;
type View = (typeof MERCHANT_VIEWS)[number];

/** Load the catalogue and activity summaries and display any request failure. */
export function Merchant({ inspector = false }: { inspector?: boolean }) {
  const [view, setView] = useState<View>(STOREFRONT);
  const [products, setProducts] = useState<MerchantProduct[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [checkouts, setCheckouts] = useState<Checkout[]>([]);
  const [orders, setOrders] = useState<Order[]>([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    Promise.all([
      api<MerchantProduct[]>("/merchant/products"),
      api<Checkout[]>("/merchant/checkouts"),
      api<Order[]>("/merchant/orders"),
      api<Category[]>("/merchant/categories"),
    ])
      .then(([catalogue, checkoutSummaries, completedOrders, categoryGroups]) => {
        if (!active) return;
        setProducts(catalogue);
        setCheckouts(checkoutSummaries);
        setOrders(completedOrders);
        setCategories(categoryGroups);
      })
      .catch((cause: unknown) => {
        if (active) setError(requestErrorMessage(cause, "Could not load Merchant data. Please try again."));
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  return (
    <div className="merchant-module">
      <nav className="merchant-views" aria-label="Merchant views">
        {MERCHANT_VIEWS.map((name) => (
          <button
            key={name}
            type="button"
            className={view === name ? "active" : ""}
            aria-pressed={view === name}
            onClick={() => setView(name)}
          >
            {name}
          </button>
        ))}
      </nav>
      <ErrorBox error={error} />
      {loading && <Skeleton rows={5} />}
      <div hidden={loading} aria-busy={loading}>
        {view === STOREFRONT ? (
          <Storefront
            inspector={inspector}
            products={products}
            categories={categories}
            checkouts={checkouts}
            onError={setError}
          />
        ) : (
          <Inventory
            inspector={inspector}
            products={products}
            categories={categories}
            checkouts={checkouts}
            orders={orders}
            onError={setError}
          />
        )}
      </div>
    </div>
  );
}
