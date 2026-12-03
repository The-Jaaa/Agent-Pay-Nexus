import { useCallback, useEffect, useState } from "react";
import { api } from "../api";
import type { Checkout, Mandate } from "../api";
import { Empty, ErrorBox, money, Status } from "../components";

export function Wallet({ inspector, onBank }: { inspector: boolean; onBank: () => void }) {
  const [reviews, setReviews] = useState<Checkout[]>([]); const [mandates, setMandates] = useState<Mandate[]>([]); const [error, setError] = useState("");
  const load = useCallback(async () => { setReviews(await api("/wallet/reviews")); setMandates(await api("/wallet/mandates")); }, []);
  useEffect(() => { load().catch(e => setError(e.message)); }, [load]);
  const decide = async (id: string, approval: boolean) => { setError(""); try { await api(`/wallet/reviews/${id}/${approval ? "approve" : "reject"}`, { method: "POST", body: JSON.stringify(approval ? { credential_id: "credential-demo" } : { reason: "User rejected the exact terms" }) }); await load(); if (approval) onBank(); } catch (e) { setError((e as Error).message); } };
  return <><div className="notice">Trusted Surface: the shopper must review the exact item, merchant, total and expiry before approval.</div><ErrorBox error={error}/><div className="two-col"><section><h2>Purchase reviews</h2>{reviews.map(row => <article className="card review" key={row.id}><div className="row"><h3>Checkout {row.id.slice(-6)}</h3><Status value={row.approval_status}/></div><dl><div><dt>Merchant</dt><dd>{row.merchant_evidence}</dd></div><div><dt>Total</dt><dd>{money(row.total)}</dd></div><div><dt>Expires</dt><dd>{new Date(row.expires_at).toLocaleTimeString()}</dd></div></dl><div className="actions"><button className="primary" onClick={() => decide(row.id, true)}>Approve exact terms</button><button className="danger" onClick={() => decide(row.id, false)}>Reject</button></div></article>)}{!reviews.length && <Empty text="No checkout is waiting for review." />}</section><section><h2>Mandate vault</h2>{mandates.map(row => <article className="card compact" key={row.id}><div className="row"><strong>{row.type}</strong><Status value={row.status}/></div><p>Checkout {row.checkout_id.slice(-8)}</p>{inspector && <div className="inspector-data"><span>Signer role: {row.signer_role}</span><span>Key reference: {row.key_id}</span></div>}</article>)}{!mandates.length && <Empty text="Approved mandates will appear here." />}</section></div></>;
}
