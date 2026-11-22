# Physical MVP database

Generated from SQLAlchemy metadata in `backend/app/models.py`. There are **17 tables**. This describes the current local schema, not every conceptual entity in the ER/EER diagrams. Startup uses `create_all`; no versioned migrations exist.

SQLite is the default; PostgreSQL is configured through Compose. SQLite foreign-key enforcement is not explicitly enabled with PRAGMA. Money columns use Numeric(12,2), while API views convert Decimal to float. Datetime timezone handling includes an approval-time fallback for SQLite-naive timestamps.

Unique constraints include session trace, cart per session, checkout per cart/hash, approval per checkout, order per checkout/payment transaction, global payment idempotency key, ledger/receipt per transaction and receipt reference. There are no explicit database CHECK constraints for nonnegative balances or stock.

## Relationships and indexes

## accounts

| Column | Type | Null | PK | Foreign key |
|---|---|---|---|---|
| id | VARCHAR(40) | False | True | — |
| owner_id | VARCHAR(80) | False | False | — |
| masked_number | VARCHAR(40) | False | False | — |
| balance | NUMERIC(12, 2) | False | False | — |
| payment_limit | NUMERIC(12, 2) | False | False | — |
| currency | VARCHAR(3) | False | False | — |
| status | VARCHAR(32) | False | False | — |

Constraints: PrimaryKeyConstraint(id)

Indexes: ix_accounts_owner_id(owner_id)

## audit_events

| Column | Type | Null | PK | Foreign key |
|---|---|---|---|---|
| id | VARCHAR(40) | False | True | — |
| trace_id | VARCHAR(40) | False | False | — |
| transaction_id | VARCHAR(40) | True | False | — |
| component | VARCHAR(60) | False | False | — |
| event_type | VARCHAR(100) | False | False | — |
| outcome | VARCHAR(32) | False | False | — |
| details_json | TEXT | False | False | — |
| created_at | DATETIME | False | False | — |

Constraints: PrimaryKeyConstraint(id)

Indexes: ix_audit_events_transaction_id(transaction_id); ix_audit_events_event_type(event_type); ix_audit_events_created_at(created_at); ix_audit_events_trace_id(trace_id); ix_audit_events_component(component); ix_audit_events_outcome(outcome)

## mock_credentials

| Column | Type | Null | PK | Foreign key |
|---|---|---|---|---|
| id | VARCHAR(40) | False | True | — |
| owner_id | VARCHAR(80) | False | False | — |
| label | VARCHAR(100) | False | False | — |
| masked_value | VARCHAR(40) | False | False | — |
| active | BOOLEAN | False | False | — |

Constraints: PrimaryKeyConstraint(id)

Indexes: ix_mock_credentials_owner_id(owner_id)

## products

| Column | Type | Null | PK | Foreign key |
|---|---|---|---|---|
| id | VARCHAR(40) | False | True | — |
| merchant_id | VARCHAR(40) | False | False | — |
| name | VARCHAR(160) | False | False | — |
| description | TEXT | False | False | — |
| price | NUMERIC(12, 2) | False | False | — |
| currency | VARCHAR(3) | False | False | — |
| stock | INTEGER | False | False | — |
| active | BOOLEAN | False | False | — |

Constraints: PrimaryKeyConstraint(id)

Indexes: ix_products_name(name); ix_products_merchant_id(merchant_id)

## shopping_sessions

| Column | Type | Null | PK | Foreign key |
|---|---|---|---|---|
| id | VARCHAR(40) | False | True | — |
| shopper_id | VARCHAR(80) | False | False | — |
| trace_id | VARCHAR(40) | False | False | — |
| status | VARCHAR(32) | False | False | — |
| budget | NUMERIC(12, 2) | False | False | — |
| currency | VARCHAR(3) | False | False | — |
| created_at | DATETIME | False | False | — |

Constraints: PrimaryKeyConstraint(id)

Indexes: ix_shopping_sessions_trace_id(trace_id) UNIQUE; ix_shopping_sessions_shopper_id(shopper_id)

## carts

| Column | Type | Null | PK | Foreign key |
|---|---|---|---|---|
| id | VARCHAR(40) | False | True | — |
| session_id | VARCHAR(40) | False | False | shopping_sessions.id |
| status | VARCHAR(32) | False | False | — |
| total | NUMERIC(12, 2) | False | False | — |

Constraints: PrimaryKeyConstraint(id); ForeignKeyConstraint(session_id)

Indexes: ix_carts_session_id(session_id) UNIQUE

## session_progress

| Column | Type | Null | PK | Foreign key |
|---|---|---|---|---|
| id | VARCHAR(40) | False | True | — |
| session_id | VARCHAR(40) | False | False | shopping_sessions.id |
| step | VARCHAR(80) | False | False | — |
| message | TEXT | False | False | — |
| created_at | DATETIME | False | False | — |

Constraints: ForeignKeyConstraint(session_id); PrimaryKeyConstraint(id)

Indexes: ix_session_progress_session_id(session_id)

## shopping_requests

| Column | Type | Null | PK | Foreign key |
|---|---|---|---|---|
| id | VARCHAR(40) | False | True | — |
| session_id | VARCHAR(40) | False | False | shopping_sessions.id |
| query | TEXT | False | False | — |
| constraints_json | TEXT | False | False | — |

Constraints: ForeignKeyConstraint(session_id); PrimaryKeyConstraint(id)

Indexes: ix_shopping_requests_session_id(session_id)

## cart_items

| Column | Type | Null | PK | Foreign key |
|---|---|---|---|---|
| id | VARCHAR(40) | False | True | — |
| cart_id | VARCHAR(40) | False | False | carts.id |
| product_id | VARCHAR(40) | False | False | products.id |
| quantity | INTEGER | False | False | — |
| unit_price | NUMERIC(12, 2) | False | False | — |

Constraints: ForeignKeyConstraint(cart_id); PrimaryKeyConstraint(id); ForeignKeyConstraint(product_id)

Indexes: ix_cart_items_product_id(product_id); ix_cart_items_cart_id(cart_id)

## checkouts

| Column | Type | Null | PK | Foreign key |
|---|---|---|---|---|
| id | VARCHAR(40) | False | True | — |
| cart_id | VARCHAR(40) | False | False | carts.id |
| merchant_id | VARCHAR(40) | False | False | — |
| total | NUMERIC(12, 2) | False | False | — |
| currency | VARCHAR(3) | False | False | — |
| status | VARCHAR(32) | False | False | — |
| checkout_hash | VARCHAR(64) | False | False | — |
| checkout_jwt | TEXT | False | False | — |
| expires_at | DATETIME | False | False | — |
| created_at | DATETIME | False | False | — |

Constraints: UniqueConstraint(checkout_hash); UniqueConstraint(cart_id); ForeignKeyConstraint(cart_id); PrimaryKeyConstraint(id)

Indexes: ix_checkouts_merchant_id(merchant_id)

## approval_requests

| Column | Type | Null | PK | Foreign key |
|---|---|---|---|---|
| id | VARCHAR(40) | False | True | — |
| checkout_id | VARCHAR(40) | False | False | checkouts.id |
| status | VARCHAR(32) | False | False | — |
| decided_at | DATETIME | True | False | — |

Constraints: PrimaryKeyConstraint(id); ForeignKeyConstraint(checkout_id)

Indexes: ix_approval_requests_checkout_id(checkout_id) UNIQUE

## mandates

| Column | Type | Null | PK | Foreign key |
|---|---|---|---|---|
| id | VARCHAR(40) | False | True | — |
| mandate_type | VARCHAR(32) | False | False | — |
| checkout_id | VARCHAR(40) | False | False | checkouts.id |
| status | VARCHAR(32) | False | False | — |
| payload_json | TEXT | False | False | — |
| payload_hash | VARCHAR(64) | False | False | — |
| created_at | DATETIME | False | False | — |

Constraints: ForeignKeyConstraint(checkout_id); PrimaryKeyConstraint(id)

Indexes: ix_mandates_payload_hash(payload_hash); ix_mandates_mandate_type(mandate_type); ix_mandates_checkout_id(checkout_id)

## orders

| Column | Type | Null | PK | Foreign key |
|---|---|---|---|---|
| id | VARCHAR(40) | False | True | — |
| checkout_id | VARCHAR(40) | False | False | checkouts.id |
| payment_transaction_id | VARCHAR(40) | False | False | — |
| status | VARCHAR(32) | False | False | — |
| completed_at | DATETIME | False | False | — |

Constraints: UniqueConstraint(payment_transaction_id); PrimaryKeyConstraint(id); ForeignKeyConstraint(checkout_id)

Indexes: ix_orders_checkout_id(checkout_id) UNIQUE

## payment_transactions

| Column | Type | Null | PK | Foreign key |
|---|---|---|---|---|
| id | VARCHAR(40) | False | True | — |
| checkout_id | VARCHAR(40) | False | False | checkouts.id |
| mandate_id | VARCHAR(40) | False | False | mandates.id |
| account_id | VARCHAR(40) | False | False | accounts.id |
| idempotency_key | VARCHAR(120) | False | False | — |
| request_hash | VARCHAR(64) | False | False | — |
| amount | NUMERIC(12, 2) | False | False | — |
| status | VARCHAR(32) | False | False | — |
| outcome | VARCHAR(32) | False | False | — |
| reason | TEXT | True | False | — |
| created_at | DATETIME | False | False | — |

Constraints: ForeignKeyConstraint(account_id); ForeignKeyConstraint(mandate_id); ForeignKeyConstraint(checkout_id); UniqueConstraint(idempotency_key); PrimaryKeyConstraint(id)

Indexes: ix_payment_transactions_mandate_id(mandate_id); ix_payment_transactions_account_id(account_id); ix_payment_transactions_checkout_id(checkout_id)

## signatures

| Column | Type | Null | PK | Foreign key |
|---|---|---|---|---|
| id | VARCHAR(40) | False | True | — |
| mandate_id | VARCHAR(40) | False | False | mandates.id |
| signer_role | VARCHAR(80) | False | False | — |
| key_id | VARCHAR(120) | False | False | — |
| value | TEXT | False | False | — |
| created_at | DATETIME | False | False | — |

Constraints: ForeignKeyConstraint(mandate_id); PrimaryKeyConstraint(id)

Indexes: ix_signatures_mandate_id(mandate_id)

## ledger_entries

| Column | Type | Null | PK | Foreign key |
|---|---|---|---|---|
| id | VARCHAR(40) | False | True | — |
| transaction_id | VARCHAR(40) | False | False | payment_transactions.id |
| account_id | VARCHAR(40) | False | False | accounts.id |
| amount | NUMERIC(12, 2) | False | False | — |
| entry_type | VARCHAR(16) | False | False | — |
| balance_after | NUMERIC(12, 2) | False | False | — |
| created_at | DATETIME | False | False | — |

Constraints: ForeignKeyConstraint(transaction_id); PrimaryKeyConstraint(id); UniqueConstraint(transaction_id); ForeignKeyConstraint(account_id)

Indexes: ix_ledger_entries_account_id(account_id)

## receipts

| Column | Type | Null | PK | Foreign key |
|---|---|---|---|---|
| id | VARCHAR(40) | False | True | — |
| transaction_id | VARCHAR(40) | False | False | payment_transactions.id |
| reference | VARCHAR(80) | False | False | — |
| issued_at | DATETIME | False | False | — |

Constraints: PrimaryKeyConstraint(id); ForeignKeyConstraint(transaction_id); UniqueConstraint(transaction_id); UniqueConstraint(reference)

Indexes: None

## Conceptual versus physical design

No separate User, Merchant, Role, InventoryReservation, IntentMandate or versioned AP2 schema table exists in this MVP. `AuditEvent.transaction_id` and `Order.payment_transaction_id` are strings rather than declared foreign keys. JSON evidence/details/constraints are stored as Text. CartItem has an ORM delete-orphan relationship; several dependent columns declare ondelete CASCADE, but database-engine behavior still needs validation. Do not migrate conceptual diagrams into production tables without a reviewed schema decision.
