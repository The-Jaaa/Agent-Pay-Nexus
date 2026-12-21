/** Shared status and stock badges for Shopping offers and activity. */

import { statusLabel, statusTone } from "./model";

/** Render the session status label and its visual tone. */
export function StatusChip({ status }: { status: string }) {
  return <span className={`status ${statusTone(status)}`}>{statusLabel(status)}</span>;
}

/** Show the available stock or explain that the requested quantity is unavailable. */
export function StockChip({ stock, quantity }: { stock: number; quantity: number }) {
  return stock < quantity ? (
    <span className="status bad">Not enough stock</span>
  ) : (
    <span className="status ok">{stock} in stock</span>
  );
}
