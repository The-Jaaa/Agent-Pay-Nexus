# Overall_ER_Approval_Reference_Candidate.pdf

Source SHA-256: `1408ffc88813b2f71d83b34ea9890739b16f8e25fe4f07fdd2b61f37e0a5fe41`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

PARTICIPANT
uuid participant_id PK
string display_name
string role
string oidc_subject UQ
string status
timestamp created_at
USER
uuid participant_id PK,FK
MERCHANT
uuid participant_id PK,FK
string merchant_name
WALLET
uuid wallet_id PK
uuid user_id FK
string status
timestamp created_at
MOCK_CREDENTIAL
uuid credential_id PK
uuid wallet_id FK
uuid account_id FK
string credential_type
string credential_ref UQ
string status
BANK_ACCOUNT
uuid account_id PK
uuid user_id FK
string account_no UQ
decimal balance
decimal daily_limit
decimal per_txn_limit
string currency
string status
PRODUCT
uuid product_id PK
uuid merchant_id FK
string sku UQ
string name
string description
decimal unit_price
string currency
boolean active
INVENTORY_RECORD
uuid product_id PK,FK
int quantity_on_hand
timestamp updated_at
SHOPPING_SESSION
uuid session_id PK
uuid user_id FK
string trace_id UQ
text original_intent
jsonb constraints
timestamp started_at
timestamp ended_at
string status
CHECKOUT
uuid checkout_id PK
uuid session_id FK
uuid merchant_id FK
uuid product_id FK
int quantity
decimal unit_price_snapshot
decimal total_amount
string currency
string status
timestamp created_at
timestamp expires_at
MANDATE
uuid mandate_id PK
uuid session_id FK
uuid issuer_id FK
string schema_version
string mandate_type
jsonb payload
string payload_hash
timestamp issued_at
timestamp expires_at
string status
CheckoutMandate
uuid mandate_id PK,FK
uuid checkout_id FK,UQ
string checkout_hash
PAYMENT_MANDATE
uuid mandate_id PK,FK
uuid checkout_mandate_id FK,UQ
uuid wallet_id FK
uuid credential_id FK
decimal amount
string currency
timestamp approved_at
SIGNATURE
uuid signature_id PK
uuid mandate_id FK
string key_ref
string algorithm
string signature_value
timestamp signed_at
PAYMENT_TRANSACTION
uuid transaction_id PK
uuid payment_mandate_id FK,UQ
uuid account_id FK
uuid merchant_id FK
string idempotency_key UQ
decimal amount
string currency
string status
string decision_reason
timestamp decided_at
LEDGER_ENTRY
uuid entry_id PK
uuid account_id FK
uuid transaction_id FK,UQ
decimal amount
decimal balance_after
string entry_type
timestamp created_at
ORDER
uuid order_id PK
uuid checkout_id FK,UQ
uuid transaction_id FK,UQ
string status
timestamp completed_at
RECEIPT
uuid receipt_id PK
uuid transaction_id FK,UQ
string receipt_no UQ
decimal total_amount
timestamp issued_at
jsonb receipt_document
AUDIT_EVENT
uuid event_id PK
string trace_id
uuid transaction_id FK,NU
uuid session_id FK,NU
uuid actor_id FK
string action
timestamp occurred_at
string outcome
jsonb details
has user profile
has merchant profile
starts
owns
holds
catalogues
has inventory
produces
issues
selected in
records
issues
has
has checkout details
has payment details
is bound by
authorizes
presents
reviewed through
stores
backs
creates
selected for
authorizes
funds
receives result
records
creates
returns
fulfilled as
determines
traced by
acts in
emits
APPROVAL_REQUEST
uuid approval_id PK
uuid checkout_id FK
uuid wallet_id FK
string channel
jsonb presented_summary
string status
timestamp requested_at
timestamp decided_at
Proposed approval-reference correction:
APPROVAL_REQUEST references CHECKOUT before consent.
Approved CheckoutMandate stays optional and requires an approved decision for that same checkout/hash.
Physical FK direction and storage design require team ratification.
