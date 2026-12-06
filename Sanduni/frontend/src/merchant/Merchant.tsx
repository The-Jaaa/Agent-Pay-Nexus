import { useCallback, useEffect, useState } from "react";
import { api } from "../api";
import type { Checkout, Product } from "../api";
import { ErrorBox } from "../components";
import { Inventory } from "./Inventory";
import { Storefront } from "./Storefront";
import type { Order } from "./model";
import "./merchant.css";

type View = "Storefront" | "Inventory & orders";

export function Merchant() {
  const [view, setView] = useState<View>("Storefront");
  const [products, setProducts] = useState<Product[]>([]);
  const [checkouts, setCheckouts] = useState<Checkout[]>([]);
  const [orders, setOrders] = useState<Order[]>([]);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    const [inventory, snapshots, completed] = await Promise.all([
      api<Product[]>("/merchant/products"), api<Checkout[]>("/merchant/checkouts"), api<Order[]>("/merchant/orders"),
    ]);
    setProducts(inventory);
    setCheckouts(snapshots);
    setOrders(completed);
  }, []);
  useEffect(() => { load().catch(cause => setError(cause.message)); }, [load]);

  return <div className="merchant-module">
    <nav className="merchant-views" aria-label="Merchant views">
      {(["Storefront", "Inventory & orders"] as View[]).map(name => <button key={name} type="button"
        className={view === name ? "active" : ""} aria-pressed={view === name} onClick={() => setView(name)}>{name}</button>)}
    </nav>
    <ErrorBox error={error} />
    {view === "Storefront"
      ? <Storefront products={products} checkouts={checkouts} onError={setError} />
      : <Inventory products={products} checkouts={checkouts} orders={orders} />}
  </div>;
}
