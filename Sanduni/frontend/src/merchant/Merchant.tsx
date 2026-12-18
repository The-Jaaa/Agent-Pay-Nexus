import { useCallback, useEffect, useState } from "react";
import { api } from "../api";
import type { Checkout } from "../api";
import { ErrorBox, Skeleton } from "../components";
import { Inventory } from "./Inventory";
import { Storefront } from "./Storefront";
import type { Category, MerchantProduct, Order } from "./model";
import "./merchant.css";

type View = "Storefront" | "Inventory & orders";

export function Merchant({ inspector = false }: { inspector?: boolean }) {
  const [view, setView] = useState<View>("Storefront");
  const [products, setProducts] = useState<MerchantProduct[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [checkouts, setCheckouts] = useState<Checkout[]>([]);
  const [orders, setOrders] = useState<Order[]>([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  const load = useCallback(async () => {
    const [inventory, snapshots, completed, groups] = await Promise.all([
      api<MerchantProduct[]>("/merchant/products"), api<Checkout[]>("/merchant/checkouts"),
      api<Order[]>("/merchant/orders"), api<Category[]>("/merchant/categories"),
    ]);
    setProducts(inventory);
    setCheckouts(snapshots);
    setOrders(completed);
    setCategories(groups);
  }, []);
  useEffect(() => { load().catch(cause => setError(cause.message)).finally(() => setLoading(false)); }, [load]);

  return <div className="merchant-module">
    <nav className="merchant-views" aria-label="Merchant views">
      {(["Storefront", "Inventory & orders"] as View[]).map(name => <button key={name} type="button"
        className={view === name ? "active" : ""} aria-pressed={view === name} onClick={() => setView(name)}>{name}</button>)}
    </nav>
    <ErrorBox error={error} />
    {loading && <Skeleton rows={5} />}
    <div hidden={loading} aria-busy={loading}>{view === "Storefront"
      ? <Storefront inspector={inspector} products={products} categories={categories} checkouts={checkouts} onError={setError} />
      : <Inventory inspector={inspector} products={products} categories={categories} checkouts={checkouts} orders={orders} onError={setError} />}</div>
  </div>;
}
