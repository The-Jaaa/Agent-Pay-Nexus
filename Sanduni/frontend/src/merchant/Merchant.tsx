import { useEffect, useState } from "react";
import { api } from "../api";
import type { Checkout, Product } from "../api";
import { Empty, ErrorBox, Metric, money, Status } from "../components";

type Order = { id: string; checkout_id: string; status: string };

export function Merchant() {
  const [products, setProducts] = useState<Product[]>([]);
  const [checkouts, setCheckouts] = useState<Checkout[]>([]);
  const [orders, setOrders] = useState<Order[]>([]);
  const [error, setError] = useState("");
  useEffect(() => {
    Promise.all([api<Product[]>("/merchant/products"), api<Checkout[]>("/merchant/checkouts"),
      api<Order[]>("/merchant/orders")]).then(([inventory, snapshots, completed]) => {
      setProducts(inventory);
      setCheckouts(snapshots);
      setOrders(completed);
    }).catch(cause => setError(cause.message));
  }, []);
  const orderByCheckout = new Map(orders.map(order => [order.checkout_id, order.id]));

  return <>
    <ErrorBox error={error} />
    <div className="metric-row">
      <Metric label="Active products" value={products.length} />
      <Metric label="Pending checkouts" value={checkouts.filter(row => row.status === "pending_approval").length} />
      <Metric label="Completed orders" value={orders.length} />
    </div>
    <div className="two-col">
      <section>
        <h2>Inventory</h2>
        <div className="card table-wrap"><table>
          <thead><tr><th>Product</th><th>Price</th><th>Stock</th></tr></thead>
          <tbody>{products.map(row => <tr key={row.id}><td>{row.name}</td><td>{money(row.price)}</td><td>{row.stock}</td></tr>)}</tbody>
        </table></div>
      </section>
      <section>
        <h2>Orders and checkouts</h2>
        {checkouts.map(row => <article className="card compact" key={row.id}>
          <div className="row"><strong>{row.id}</strong><Status value={row.status} /></div>
          <p>{money(row.total)} · {orderByCheckout.get(row.id) ?? row.merchant_evidence}</p>
        </article>)}
        {!checkouts.length && <Empty text="No merchant checkout has been created." />}
      </section>
    </div>
  </>;
}
