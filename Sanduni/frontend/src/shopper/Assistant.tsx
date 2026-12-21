/** Shopping conversation, offer selection, and budget validation. */

import { useEffect, useRef, useState } from "react";
import type { FormEvent } from "react";
import { Empty, ErrorBox, money, Skeleton } from "../components";
import { ProductArtwork } from "../components/ProductArtwork";
import { Search, ShoppingCart } from "lucide-react";
import { DEFAULT_CURRENCY } from "../constants";
import {
  BUDGET_INCREMENT,
  CATALOGUE_IMAGE_PREFIX,
  DEFAULT_BUDGET,
  DEFAULT_REQUEST,
  EXAMPLE_REQUESTS,
  INITIAL_OFFER_COUNT,
  SESSION_STATUS,
} from "./constants";
import { Logo } from "../components/Logo";
import { describeUnderstood, interpretationLabel, lineTotal, statusTone } from "./model";
import { StatusChip, StockChip } from "./StatusChip";
import type { Offer, RequestRecord } from "./model";

type Props = {
  inspector: boolean;
  requests: RequestRecord[];
  current?: RequestRecord;
  busy: boolean;
  onSubmit: (query: string, budget: string) => void;
  onChoose: (offer: Offer) => void;
  onCheckout: () => void;
  onWallet: (checkoutId: string) => void;
  onActivity: () => void;
};

function agentReply(record: RequestRecord) {
  const { session, offers } = record;
  if (session.clarification) return session.clarification;
  const keywords = session.understood.keywords.join(", ");
  if (!offers.length) {
    return (
      `No product in the Merchant catalogue matches ${keywords} within ${money(session.understood.max_price)}. ` +
      "Try different words or a higher budget."
    );
  }
  return `I found ${offers.length} matching ${offers.length === 1 ? "item" : "items"}. Choose one to review the checkout.`;
}

function OfferPhoto({ offer }: { offer: Offer }) {
  const [failedUrl, setFailedUrl] = useState<string>();
  const path = offer.image_url;
  if (typeof path === "string" && path.startsWith(CATALOGUE_IMAGE_PREFIX) && path !== failedUrl) {
    const url = new URL(path, window.location.origin);
    if (url.origin === window.location.origin && url.pathname.startsWith(CATALOGUE_IMAGE_PREFIX)) {
      return (
        <img
          className="offer-art offer-photo"
          src={path}
          alt={offer.name}
          loading="lazy"
          onError={() => setFailedUrl(path)}
        />
      );
    }
  }
  return (
    <div className="offer-art" aria-hidden="true">
      <ProductArtwork name={offer.name} category={offer.category} />
    </div>
  );
}

function Turn({
  record,
  active,
  busy,
  onChoose,
}: {
  record: RequestRecord;
  active: boolean;
  busy: boolean;
  onChoose: (offer: Offer) => void;
}) {
  const { session, offers, selected } = record;
  const [expanded, setExpanded] = useState(
    () => offers.findIndex((offer) => offer.product_id === selected?.product_id) >= INITIAL_OFFER_COUNT,
  );
  const shownOffers = expanded ? offers : offers.slice(0, INITIAL_OFFER_COUNT);
  const listId = `offer-list-${session.id}`;
  const quantity = session.understood.quantity;
  const sourceLabel = interpretationLabel(session);
  const timestamp = new Date(record.createdAt).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  return (
    <li className="turn">
      <div className="bubble user">
        <div className="message-meta">
          <span className="speaker">You · budget {money(session.budget)}</span>
          <time dateTime={record.createdAt}>{timestamp}</time>
        </div>
        <p>{session.query}</p>
      </div>
      <div className="agent-message">
        <span className="agent-avatar">
          <Logo size={25} />
        </span>
        <div className="bubble agent">
          <div className="message-meta">
            <span className="speaker">Shopping Agent</span>
            <time dateTime={record.createdAt}>{timestamp}</time>
          </div>
          {!session.clarification && (
            <p className="understood">{describeUnderstood(session.understood, money)}</p>
          )}
          {sourceLabel && <small className="helper">{sourceLabel}</small>}
          <p role={active ? "status" : undefined}>{agentReply(record)}</p>
          {offers.length > 0 && (
            <ul id={listId} className="offers" aria-label={`Offers for ${session.query}`}>
              {shownOffers.map((offer) => {
                const short = offer.stock < quantity;
                const chosen = selected?.product_id === offer.product_id;
                return (
                  <li key={offer.product_id} className={`offer${chosen ? " chosen" : ""}`}>
                    <OfferPhoto offer={offer} />
                    <div className="offer-body">
                      <strong>{offer.name}</strong>
                      {offer.category && (
                        <small className="offer-category">{offer.category.replaceAll("-", " ")}</small>
                      )}
                      <span className="offer-price">
                        {money(offer.price)}
                        {quantity > 1 ? ` × ${quantity} = ${money(lineTotal(offer, quantity))}` : ""}
                      </span>
                      <StockChip stock={offer.stock} quantity={quantity} />
                    </div>
                    {active && (
                      <button
                        type="button"
                        className={chosen ? "secondary" : "primary"}
                        disabled={busy || short || chosen}
                        onClick={() => onChoose(offer)}
                        aria-label={`${chosen ? "Selected" : "Select"} ${offer.name}`}
                      >
                        {chosen ? "Selected" : "Select"}
                      </button>
                    )}
                  </li>
                );
              })}
            </ul>
          )}
          {offers.length > INITIAL_OFFER_COUNT && (
            <button
              type="button"
              className="secondary offer-more"
              aria-controls={listId}
              aria-expanded={expanded}
              onClick={() => setExpanded(!expanded)}
            >
              {expanded
                ? "Show first " + INITIAL_OFFER_COUNT + " offers"
                : `Show all ${offers.length} offers`}
            </button>
          )}
        </div>
      </div>
    </li>
  );
}

function Summary({
  record,
  busy,
  inspector,
  onCheckout,
  onWallet,
  onActivity,
}: {
  record?: RequestRecord;
  busy: boolean;
  inspector: boolean;
  onCheckout: () => void;
  onWallet: (id: string) => void;
  onActivity: () => void;
}) {
  if (!record?.selected) {
    return (
      <aside className="card summary" aria-label="Checkout summary">
        <h2>Checkout summary</h2>
        <Empty text="Select an offer to see its total before you review it in the Secure Wallet." />
      </aside>
    );
  }
  const { session, selected, checkoutId, status } = record;
  const quantity = session.understood.quantity;
  const total = lineTotal(selected, quantity);
  const limit = Number(session.understood.max_price);
  const within = total <= limit;
  const handedOff = Boolean(checkoutId) && status !== SESSION_STATUS.offersReady;
  return (
    <aside className="card summary" aria-label="Checkout summary">
      <div className="row">
        <h2>Checkout summary</h2>
        <StatusChip status={status} />
      </div>
      <dl>
        <div>
          <dt>Item</dt>
          <dd>{selected.name}</dd>
        </div>
        <div>
          <dt>Unit price</dt>
          <dd>{money(selected.price)}</dd>
        </div>
        <div>
          <dt>Quantity</dt>
          <dd>{quantity}</dd>
        </div>
        <div className="total">
          <dt>Total</dt>
          <dd>{money(total)}</dd>
        </div>
      </dl>
      <p className={`budget-check ${within ? "ok" : "bad"}`}>
        {within
          ? `Within your ${money(limit)} limit (${money(limit - total)} to spare)`
          : `Over your ${money(limit)} limit by ${money(total - limit)}`}
      </p>
      {handedOff && checkoutId ? (
        <>
          <button
            type="button"
            className="primary wide"
            onClick={() => onWallet(checkoutId)}
            disabled={statusTone(status) !== "warn"}
          >
            Open Secure Wallet
          </button>
          <button type="button" className="link" onClick={onActivity}>
            Track progress in Activity
          </button>
        </>
      ) : (
        <button type="button" className="primary wide" disabled={busy || !within} onClick={onCheckout}>
          <ShoppingCart size={16} aria-hidden="true" /> Review &amp; pay in Secure Wallet
        </button>
      )}
      {inspector && (
        <p className="helper">
          The Merchant holds this price for 10 minutes. Nothing is paid until you approve the exact terms in
          the Secure Wallet.
        </p>
      )}
    </aside>
  );
}

/** Render the request form, conversation, offers and checkout summary. */
export function Assistant({
  requests,
  current,
  busy,
  inspector,
  onSubmit,
  onChoose,
  onCheckout,
  onWallet,
  onActivity,
}: Props) {
  const [query, setQuery] = useState(DEFAULT_REQUEST);
  const [budget, setBudget] = useState(DEFAULT_BUDGET);
  const [validationError, setValidationError] = useState("");
  const thread = [...requests].reverse();
  const threadRef = useRef<HTMLOListElement>(null);
  useEffect(() => {
    if (threadRef.current) threadRef.current.scrollTop = threadRef.current.scrollHeight;
  }, [requests.length]);

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const budgetInput = event.currentTarget.elements.namedItem("budget");
    const amount = Number(budget);
    if (!query.trim()) {
      setValidationError("Enter a purchase request.");
      return;
    }
    if (
      !budget.trim() ||
      !Number.isFinite(amount) ||
      amount < BUDGET_INCREMENT ||
      (budgetInput instanceof HTMLInputElement && budgetInput.validity.badInput)
    ) {
      setValidationError("Enter a budget greater than zero.");
      return;
    }
    if (budgetInput instanceof HTMLInputElement && budgetInput.validity.stepMismatch) {
      setValidationError("Enter a budget with no more than two decimal places.");
      return;
    }
    setValidationError("");
    onSubmit(query, budget);
  }

  return (
    <section className="assistant">
      <div className="card conversation">
        <h2>Shopping assistant</h2>
        {inspector && (
          <p className="helper">
            Describe what you need, for example “2 headphones under $200”. The agent finds offers but cannot
            pay. Only you can approve a purchase, in the Secure Wallet.
          </p>
        )}
        {thread.length ? (
          <ol ref={threadRef} className="thread" aria-label="Conversation" tabIndex={0}>
            {thread.map((record) => (
              <Turn
                key={record.session.id}
                record={record}
                busy={busy}
                onChoose={onChoose}
                active={record.session.id === current?.session.id && !record.checkoutId}
              />
            ))}
          </ol>
        ) : (
          <div className="shopper-empty">
            <Empty text="Your conversation with the Shopping Agent appears here." />
            <div className="example-chips">
              {EXAMPLE_REQUESTS.map(({ query: example, budget: amount }) => (
                <button
                  type="button"
                  className="secondary"
                  key={example}
                  onClick={() => {
                    setQuery(example);
                    setBudget(amount);
                    setValidationError("");
                  }}
                >
                  {example}
                </button>
              ))}
            </div>
          </div>
        )}
        {busy && (
          <div className="agent-working">
            <div className="typing-indicator" aria-hidden="true">
              <Logo size={24} />
              <span />
              <span />
              <span />
            </div>
            <Skeleton rows={2} />
          </div>
        )}
        <form className="composer" noValidate onSubmit={submit}>
          <label>
            Purchase request
            <textarea
              required
              placeholder="e.g. 2 headphones under $200"
              value={query}
              onChange={(event) => {
                setQuery(event.target.value);
                setValidationError("");
              }}
            />
          </label>
          <div className="composer-row">
            <label>
              Budget ({DEFAULT_CURRENCY})
              <input
                required
                name="budget"
                type="number"
                min={BUDGET_INCREMENT}
                step={BUDGET_INCREMENT}
                value={budget}
                onChange={(event) => {
                  setBudget(event.target.value);
                  setValidationError("");
                }}
              />
            </label>
            <button className="primary" disabled={busy}>
              <Search size={16} aria-hidden="true" />
              {busy ? "Working…" : "Find matching products"}
            </button>
          </div>
          <ErrorBox error={validationError} />
        </form>
      </div>
      <Summary
        record={current}
        busy={busy}
        inspector={inspector}
        onCheckout={onCheckout}
        onWallet={onWallet}
        onActivity={onActivity}
      />
    </section>
  );
}
