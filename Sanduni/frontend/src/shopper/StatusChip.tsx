import { statusLabel, statusTone } from "./model";

export function StatusChip({ status }: { status: string }) {
  return <span className={`status ${statusTone(status)}`}>{statusLabel(status)}</span>;
}

export function StockChip({ stock, quantity }: { stock: number; quantity: number }) {
  return stock < quantity
    ? <span className="status bad">Not enough stock</span>
    : <span className="status ok">{stock} in stock</span>;
}
