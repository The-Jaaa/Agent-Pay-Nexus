# 02_ER.pdf

Source SHA-256: `6dbb40ade4b303c55c7d4c6b1ca407bce67bf05bd5931e46eab4294f8dfa2d7d`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

AgentPay - Nexus | ER
Seneviratne MVTP ([REDACTED:student-id]) | Secure Wallet and AP2 Mandates
Proposed conceptual design | Final proposal Section 7 and Appendices B/C | Mock assets only
CHECKOUT [external]
PK checkout_id
merchant_id; total_amount; currency
checkout_hash [proposed]; expires_at
APPROVAL_REQUEST
PK approval_id
FK checkout_id -> CHECKOUT [proposed]
FK wallet_id -> WALLET [external]
presented_summary; status
requested_at; decided_at
CheckoutMandate
PK mandate_id
FK,UQ checkout_id -> CHECKOUT
FK,UQ approval_id -> APPROVAL_REQUEST [proposed]
checkout_hash; signature_ref; expires_at
PAYMENT_MANDATE
PK mandate_id
FK,UQ checkout_mandate_id -> CheckoutMandate
FK credential_id -> MOCK_CREDENTIAL
wallet_id; amount; approved_at
signature_ref; schema_version; expires_at
MOCK_CREDENTIAL
PK credential_id
FK wallet_id -> WALLET [external]
account_id [external ref]; credential_ref
credential_type; status
SIGNATURE
PK signature_id
FK mandate_id -> MANDATE [shared metadata]
key_ref; algorithm; signature_value
signed_at
review attempts1 0..*
approved decision binds
1
0..1
authorizes 10..1
selected credential
1
0..*
merchant signature
1
1..*
wallet signature
1
1..*
Mandate/signature attributes include shared MANDATE metadata (schema, issuer, issued/expiry times, binding).
SIGNATURE is linked to either mandate through its shared MANDATE key, not to both at once. Only approved valid reviews bind CheckoutMandate.
Notation: endpoint min..max cardinalities; PK primary key, FK foreign key, UQ unique. All schema details are design candidates.
