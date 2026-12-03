import { useCallback, useEffect, useState } from "react";
import { api } from "../api";
import type { Checkout, Payment, Product } from "../api";
import { Empty, ErrorBox, Metric, money, Status } from "../components";

export function Merchant() {
  const [products, setProducts] = useState<Product[]>([]); const [checkouts, setCheckouts] = useState<Checkout[]>([]); const [orders, setOrders] = useState<{id:string; checkout_id:string; status:string}[]>([]); const [payments, setPayments] = useState<Payment[]>([]); const [error, setError] = useState("");
  const load = useCallback(async () => { const [p,c,o,t] = await Promise.all([api<Product[]>("/products"), api<Checkout[]>("/merchant/checkouts"), api<{id:string; checkout_id:string; status:string}[]>("/merchant/orders"), api<Payment[]>("/bank/transactions")]); setProducts(p); setCheckouts(c); setOrders(o); setPayments(t); }, []);
  useEffect(() => { load().catch(e => setError(e.message)); }, [load]);
  const complete = async (transactionId:string) => { setError(""); try { await api("/merchant/orders/complete", {method:"POST",body:JSON.stringify({transaction_id:transactionId})}); await load(); } catch(e) { setError((e as Error).message); } };
  const orderedTransactions = new Set(orders.map(o=>o.checkout_id));
  return <><ErrorBox error={error}/><div className="metric-row"><Metric label="Active products" value={products.length}/><Metric label="Open checkouts" value={checkouts.filter(x => x.status !== "completed").length}/><Metric label="Completed orders" value={orders.length}/></div><div className="two-col"><section><h2>Inventory</h2><div className="card table-wrap"><table><thead><tr><th>Product</th><th>Price</th><th>Stock</th></tr></thead><tbody>{products.map(p => <tr key={p.id}><td>{p.name}</td><td>{money(p.price)}</td><td><Status value={p.stock ? `${p.stock} available` : "out of stock"}/></td></tr>)}</tbody></table></div></section><section><h2>Orders and checkouts</h2>{checkouts.map(c => {const payment=payments.find(p=>p.checkout_id===c.id&&p.outcome==="approved");const needsCompletion=payment&&!orderedTransactions.has(c.id);return <article className="card compact" key={c.id}><div className="row"><strong>{c.id}</strong><Status value={c.status}/></div><p>{money(c.total)} · {c.merchant_evidence}</p>{needsCompletion&&<button className="primary" onClick={()=>complete(payment.id)}>Validate payment & complete order</button>}</article>})}{!checkouts.length && <Empty text="No merchant checkout has been created." />}</section></div></>;
}
