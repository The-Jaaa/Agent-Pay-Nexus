import { useMemo, useState } from "react";
import { BadgeCheck, Boxes, Clock, PackageCheck, Search, ShoppingCart, Store, TrendingUp } from "lucide-react";
import { Checkout, money, Order, Payment, post, Product, productImage, relative, shortId, useApi } from "../api";
import { Alert, Badge, Card, Empty, KV, PageHeader, Segmented, Spinner, Stat, StatusBadge, Tech, Thumb, useApp, useCountdown } from "../ui";

const OPEN = ["pending_approval", "approved", "mandate_verified"];

function stockBadge(stock: number) {
  if (stock === 0) return <Badge tone="bad" dot>Out of stock</Badge>;
  if (stock <= 5) return <Badge tone="warn" dot>Low stock · {stock}</Badge>;
  return <Badge tone="ok" dot>In stock · {stock}</Badge>;
}

function CheckoutRow({ checkout }: { checkout: Checkout }) {
  const countdown = useCountdown(checkout.expires_at);
  const item = checkout.items[0];
  return (
    <div className="card card-pad" style={{ background: "var(--surface-2)" }}>
      <div className="row between" style={{ marginBottom: 10 }}>
        <span className="mono subtle">{shortId(checkout.id)}</span>
        {checkout.status === "pending_approval" ? <Badge tone={countdown.seconds > 120 ? "warn" : "bad"} dot><Clock />{countdown.seconds ? countdown.label : "expired"}</Badge> : <StatusBadge status={checkout.status} />}
      </div>
      <div className="row">
        {item && <Thumb productId={item.product_id} name={item.name} size={44} />}
        <div style={{ flex: 1 }}><div className="cell-title">{item?.name}</div><div className="cell-sub">Qty {item?.quantity} · price locked</div></div>
        <strong>{money(checkout.total)}</strong>
      </div>
    </div>
  );
}

export function Storefront() {
  const products = useApi<Product[]>("/products", { interval: 5000 });
  const checkouts = useApi<Checkout[]>("/merchant/checkouts", { interval: 3000 });
  const [q, setQ] = useState("");
  const open = (checkouts.data ?? []).filter((c) => OPEN.includes(c.status));
  const inCheckout = useMemo(() => {
    const map = new Map<string, number>();
    open.forEach((c) => c.items.forEach((i) => map.set(i.product_id, (map.get(i.product_id) ?? 0) + i.quantity)));
    return map;
  }, [open]);
  const list = (products.data ?? []).filter((p) => `${p.name} ${p.description}`.toLowerCase().includes(q.toLowerCase()));

  return (
    <>
      <PageHeader eyebrow="Merchant & Cart · Dahamsa" title="Storefront" description="The live catalogue the Shopping Agent searches, with stock and any checkouts currently holding a locked price."
        actions={<div className="input-icon" style={{ width: 280 }}><Search /><input className="input" placeholder="Search catalogue" aria-label="Search catalogue" value={q} onChange={(e) => setQ(e.target.value)} /></div>} />
      <div className="split">
        <div>
          <div className="section-label">Catalogue · {list.length} products</div>
          {products.loading ? <div className="row muted"><Spinner /> Loading catalogue…</div> : (
            <div className="grid cols-2">
              {list.map((p) => {
                const locked = inCheckout.get(p.id) ?? 0;
                return (
                  <article key={p.id} className={`card product-card ${locked ? "highlight" : ""}`}>
                    <div className="photo">
                      {productImage(p.id) ? <img src={productImage(p.id)!} alt={p.name} /> : <div className="empty">{p.name}</div>}
                      {locked > 0 && <Badge tone="accent"><ShoppingCart />In {locked} open checkout{locked > 1 ? "s" : ""}</Badge>}
                    </div>
                    <div className="body">
                      <div className="row between"><span className="mono subtle">{p.id.replace("product-", "SKU-").toUpperCase()}</span>{stockBadge(p.stock)}</div>
                      <h3>{p.name}</h3>
                      <p className="muted" style={{ fontSize: 13 }}>{p.description}</p>
                      <div className="row between" style={{ marginTop: "auto" }}><span className="price">{money(p.price)}</span><span className="subtle">{p.currency}</span></div>
                    </div>
                  </article>
                );
              })}
            </div>
          )}
        </div>
        <aside className="sticky">
          <Card title="Open checkouts" icon={<ShoppingCart size={16} />} subtitle="Prices locked for 10 minutes, awaiting the shopper's Wallet">
            {!open.length ? <Empty title="No open checkouts" /> : <div className="stack" style={{ gap: 10 }}>{open.map((c) => <CheckoutRow key={c.id} checkout={c} />)}</div>}
            <p className="subtle" style={{ fontSize: 12.5, marginTop: 14 }}>The merchant never sees card numbers, only signed mandates and bank results.</p>
          </Card>
        </aside>
      </div>
    </>
  );
}

export function Operations() {
  const { notify } = useApp();
  const products = useApi<Product[]>("/products", { interval: 5000 });
  const checkouts = useApi<Checkout[]>("/merchant/checkouts", { interval: 3000 });
  const orders = useApi<Order[]>("/merchant/orders", { interval: 3000 });
  const payments = useApi<Payment[]>("/bank/transactions", { interval: 3000 });
  const [filter, setFilter] = useState<"all" | "low" | "out">("all");
  const [busy, setBusy] = useState<string | null>(null);

  const byCheckout = useMemo(() => new Map((checkouts.data ?? []).map((c) => [c.id, c])), [checkouts.data]);
  const orderedPayments = new Set((orders.data ?? []).map((o) => o.payment_transaction_id));
  const awaiting = (payments.data ?? []).filter((p) => p.outcome === "approved" && !orderedPayments.has(p.id));
  const revenue = (orders.data ?? []).reduce((sum, o) => sum + (byCheckout.get(o.checkout_id)?.total ?? 0), 0);
  const open = (checkouts.data ?? []).filter((c) => OPEN.includes(c.status));
  const inventory = (products.data ?? []).filter((p) => filter === "all" || (filter === "low" && p.stock > 0 && p.stock <= 5) || (filter === "out" && p.stock === 0));

  const complete = async (payment: Payment) => {
    setBusy(payment.id);
    try {
      await post("/merchant/orders/complete", { transaction_id: payment.id });
      notify("ok", "Payment result validated and order completed.");
    } catch (e) {
      notify("bad", (e as Error).message);
    } finally {
      setBusy(null);
      orders.reload(); checkouts.reload(); products.reload();
    }
  };

  return (
    <>
      <PageHeader eyebrow="Merchant & Cart · Dahamsa" title="Inventory & orders" description="Stock, checkouts waiting on shoppers, and orders completed only after a validated bank result." />
      <div className="grid cols-4" style={{ marginBottom: 20 }}>
        <Stat label="Catalogue" value={products.data?.length ?? "—"} unit="products" icon={<Boxes size={16} />} hint={`${(products.data ?? []).filter((p) => p.stock === 0).length} out of stock`} />
        <Stat label="Open checkouts" value={open.length} icon={<Clock size={16} />} hint="Awaiting shopper approval or payment" />
        <Stat label="Completed orders" value={orders.data?.length ?? "—"} icon={<PackageCheck size={16} />} hint="One per approved payment" />
        <Stat label="Revenue (demo)" value={money(revenue)} icon={<TrendingUp size={16} />} hint="Simulated, from approved payments" />
      </div>
      <div className="stack">
        {awaiting.length > 0 && (
          <Card title="Payment results to validate" icon={<BadgeCheck size={16} />} subtitle="Normally forwarded by the Wallet automatically. Validate manually if forwarding failed.">
            <div className="stack" style={{ gap: 10 }}>
              {awaiting.map((p) => {
                const c = byCheckout.get(p.checkout_id);
                return (
                  <div key={p.id} className="row between card card-pad" style={{ background: "var(--surface-2)" }}>
                    <div><div className="cell-title">{c?.items[0]?.name ?? "Checkout"} · {money(p.amount)}</div><div className="cell-sub">Receipt {p.receipt_reference}</div></div>
                    <button className="btn primary sm" disabled={busy !== null} onClick={() => complete(p)}>{busy === p.id ? <Spinner /> : null}Validate & complete order</button>
                  </div>
                );
              })}
            </div>
          </Card>
        )}
        <div className="split-wide">
          <Card title="Recent orders" icon={<PackageCheck size={16} />} bodyClass="table-wrap">
            {!orders.data?.length ? <Empty title="No orders yet" /> : (
              <table>
                <thead><tr><th>Order</th><th>Item</th><th className="num">Total</th><th>Completed</th></tr></thead>
                <tbody>
                  {orders.data.map((o) => {
                    const c = byCheckout.get(o.checkout_id);
                    return (
                      <tr key={o.id}>
                        <td className="mono">{shortId(o.id)}</td>
                        <td><div className="cell-title">{c?.items[0]?.name}</div><Tech><div className="cell-sub mono">{o.payment_transaction_id}</div></Tech></td>
                        <td className="num">{c ? money(c.total) : "—"}</td>
                        <td className="subtle">{relative(o.completed_at)}</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            )}
          </Card>
          <Card title="Checkouts" icon={<Store size={16} />} subtitle="Latest first">
            {!checkouts.data?.length ? <Empty title="No checkouts yet" /> : (
              <KV rows={checkouts.data.slice(0, 6).map((c) => [<span><span className="cell-title">{c.items[0]?.name}</span> <span className="mono subtle">{shortId(c.id)}</span></span>, <StatusBadge status={c.status} />])} />
            )}
          </Card>
        </div>
        <Card title="Inventory" icon={<Boxes size={16} />} actions={<Segmented label="Filter inventory" value={filter} onChange={setFilter} options={[{ value: "all", label: "All" }, { value: "low", label: "Low stock" }, { value: "out", label: "Out of stock" }]} />} bodyClass="table-wrap">
          <table>
            <thead><tr><th>Product</th><th>SKU</th><th className="num">Unit price</th><th className="num">On hand</th><th className="num">In open checkouts</th><th>Status</th></tr></thead>
            <tbody>
              {inventory.map((p) => {
                const held = open.filter((c) => c.items.some((i) => i.product_id === p.id)).length;
                return (
                  <tr key={p.id}>
                    <td><div className="row"><Thumb productId={p.id} name={p.name} size={36} /><span className="cell-title">{p.name}</span></div></td>
                    <td className="mono subtle">{p.id.replace("product-", "SKU-").toUpperCase()}</td>
                    <td className="num">{money(p.price)}</td>
                    <td className="num">{p.stock}</td>
                    <td className="num">{held || <span className="subtle">0</span>}</td>
                    <td>{stockBadge(p.stock)}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
          {!inventory.length && <Empty title="Nothing in this filter" />}
        </Card>
        <Alert tone="info">Stock is reduced only when an order completes after a validated payment. Open checkouts lock the price, not the stock.</Alert>
      </div>
    </>
  );
}
