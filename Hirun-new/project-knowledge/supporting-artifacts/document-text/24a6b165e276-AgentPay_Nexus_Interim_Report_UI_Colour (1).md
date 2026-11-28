# AgentPay_Nexus_Interim_Report_UI_Colour (1).pdf

Source SHA-256: `24a6b165e276ebef289055194c1aeecff1e9de5cf41e17573d9a44647952ef64`

Extracted text only. Original layout, embedded images, signatures and binary attachments are not reproduced. Original remains at its source path.

## Page 1

 
Interim  Report
 
Level  2  
AgentPay  Nexus  AP2  End  to  End  Agentic  Payment  Web  Application  
Reference  Implementation  
AgentOps  
Group  30  
[REDACTED:student-id]  Jayalath  J.H.P.H.K.  [REDACTED:student-id]  Dahamsa  WKMS  [REDACTED:student-id]  Seneviratne  MVTP  [REDACTED:student-id]  Udeshika  P  S  [REDACTED:student-id]  Kamburawala  K.K.D.S.V.   
Faculty  of  Information  Technology  
University  of  Moratuwa  
2026  
 

## Page 2

 
Interim  Report
 
Level  2  
AgentPay  Nexus  AP2  End  to  End  Agentic  Payment  Web  Application  
Reference  Implementation  
AgentOps  
Group  30  
[REDACTED:student-id]  Jayalath  J.H.P.H.K.  [REDACTED:student-id]  Dahamsa  WKMS  [REDACTED:student-id]  Seneviratne  MVTP  [REDACTED:student-id]  Udeshika  P  S  [REDACTED:student-id]  Kamburawala  K.K.D.S.V.   
Supervised  by  Ms.  Nipuni  Chandamali  
Industry  Mentor  Organization  WSO2  
 
Faculty  of  Information  Technology  
University  of  Moratuwa  
2026  
 

## Page 3

Abstract
 
A  shopping  request  does  not  by  itself  authorize  an  exact  payment.  AgentPay  Nexus  
addresses
 
this
 
gap
 
through
 
a
 
proposed
 
purchase
 
journey
 
in
 
which
 
the
 
shopper
 
reviews
 
the
 
checkout,
 
gives
 
explicit
 
approval
 
and
 
receives
 
a
 
traceable
 
payment
 
outcome.
 
The
 
project
 
uses
 
simulated
 
identities,
 
products,
 
credentials
 
and
 
funds
 
to
 
examine
 
how
 
purchase
 
intent,
 
consent
 
and
 
payment
 
evidence
 
can
 
remain
 
consistent
 
across
 
services.
 
The  design  divides  responsibility  among  a  Conversational  Shopping  Agent,  Merchant  
and
 
Cart
 
service,
 
Secure
 
Wallet,
 
Mock
 
Bank,
 
and
 
Audit
 
and
 
Monitoring
 
service.
 
It
 
specifies
 
how
 
the
 
shopper
 
supplies
 
a
 
request
 
and
 
constraints,
 
how
 
the
 
Merchant
 
prepares
 
checkout
 
evidence,
 
and
 
how
 
the
 
Wallet
 
presents
 
the
 
exact
 
terms
 
for
 
approval.
 
Bank
 
verification
 
and
 
order
 
completion
 
are
 
defined
 
as
 
separate
 
responsibilities.
 
The
 
retry
 
design
 
distinguishes
 
a
 
matching
 
request,
 
which
 
receives
 
its
 
recorded
 
outcome,
 
from
 
conflicting
 
reuse,
 
which
 
is
 
rejected
 
without
 
another
 
payment
 
or
 
order
 
completion.
 
The  interim  work  includes  a  requirements  specification,  allocated  component  
responsibilities,
 
Unified
 
Modeling
 
Language
 
diagrams,
 
eleven
 
earlier
 
HTML
 
and
 
Google
 
Stitch
 
prototype
 
screens,
 
and
 
a
 
newer
 
interactive
 
Figma
 
design.
 
The
 
earlier
 
screens
 
provide
 
sample
 
records
 
and
 
limited
 
local
 
interactions.
 
The
 
Figma
 
design
 
organizes
 
fifteen
 
active
 
core
 
screens
 
into
 
six
 
module-oriented
 
flows
 
with
 
a
 
shared
 
collapsible
 
sidebar,
 
revised
 
approval
 
and
 
payment-pending
 
states,
 
negative-case
 
previews,
 
and
 
consolidated
 
administration
 
controls.
 
Both
 
interface
 
generations
 
illustrate
 
proposed
 
behavior;
 
they
 
do
 
not
 
demonstrate
 
persistent
 
payment
 
processing
 
or
 
integrated
 
backend
 
services.
 
The
 
analysis
 
and
 
design
 
identify
 
the
 
consent,
 
verification,
 
rejection
 
and
 
retry
 
controls
 
that
 
implementation
 
must
 
preserve.
 
1  

## Page 4

Table  of  Contents
 
Chapter  1  Introduction  to  AgentPay  Nexus  1 
1.1  Introduction  1 
1.2  Background  and  motivation  1 
1.3  Problem  and  project  scope  1 
1.4  Aim  and  objectives  2 
1.5  Proposed  solution  and  interim  position  2 
1.6  Report  structure  3 
1.7  Summary  3 
Chapter  2  Related  Approaches  to  Agentic  Commerce  4 
2.1  Introduction  4 
2.2  Payment  authorization  and  evidence  4 
2.3  Agent  communication  and  tool  access  4 
2.4  Comparison  and  design  implications  5 
2.5  Identified  project  need  5 
2.6  Summary  6 
Chapter  3  Technologies  and  Development  Method  7 
3.1  Introduction  7 
3.2  Frontend  and  user  interaction  7 
3.3  Backend  validation  and  storage  7 
3.4  Protocol  and  security  boundaries  8 
3.5  Deployment  and  observability  8 
3.6  Iterative  development  and  collaboration  8 
3.7  Summary  9 
Chapter  4  Proposed  Agent  Assisted  Payment  Approach  11 
4.1  Introduction  11 
4.2  Users  inputs  and  outputs  11 
2  

## Page 5

4.3  Normal  purchase  journey  11 
4.4  Failure  rejection  and  idempotency  12 
4.5  Administrative  controls  and  audit  visibility  12 
4.6  Summary  13 
Chapter  5  Requirements  Analysis  and  System  Design  14 
5.1  Introduction  14 
5.2  Requirements  and  acceptance  boundaries  14 
5.3  Component  interactions  15 
5.4  Component  design  responsibilities  17 
5.4.1  Conversational  Shopping  Agent  17 5.4.2  Merchant  and  Cart  17 5.4.3  Secure  Wallet  and  mandates  17 5.4.4  Mock  Bank  and  Payment  17 5.4.5  Audit  Transaction  and  Monitoring  18 5.5  Behavioral  and  structural  UML  models  18 
5.6  Interface  and  data  consistency  18 
5.7  Summary  19 
Chapter  6  UI  Prototyping  and  Early  Implementation  20 
6.1  Introduction  20 
6.2  Prototype  coverage  20 
6.3  Intended  user  interface  flow  21 
6.4  Existing  HTML  behavior  and  implementation  boundary  21 
6.5  Prototype  review  observations  23 
6.6  Summary  23 
Chapter  7  Discussion  and  Remaining  Work  24 
7.1  Introduction  24 
7.2  Progress  against  the  objectives  24 
7.3  Design  findings  and  limitations  25 
3  

## Page 6

7.4  Planned  evaluation  25 
7.5  Remaining  development  plan  26 
7.6  Summary  26 
References  27 
Appendix  A  Individual's  Contribution  to  the  Project  29 
Jayalath  J.H.P.H.K.  [REDACTED:student-id]  29 
Dahamsa  WKMS  [REDACTED:student-id]  30 
Seneviratne  MVTP  [REDACTED:student-id]  31 
Udeshika  P  S  [REDACTED:student-id]  32 
Kamburawala  K.K.D.S.V.  [REDACTED:student-id]  33 
Appendix  B  Software  Requirements  and  User  Stories  34 
B.1  Purpose  and  scope  34 
B.2  Functional  requirements  34 
B.3  Non  functional  requirements  36 
B.4  User  stories  and  acceptance  conditions  37 
US01  Mock  identity  and  role  access  37 US02  Conversational  request  capture  38 US03  Agent  response  streaming  38 US04  Product  discovery  38 US05  Price  and  inventory  validation  38 US06  Cart  and  checkout  creation  38 US07  Trusted  purchase  review  39 US08  Checkout  evidence  39 US09  Payment  mandate  39 US10  Mandate  verification  39 US11  Payment  execution  39 US12  Ledger  and  receipts  40 US13  Order  completion  40 US14  Audit  event  collection  40 US15  Audit  and  monitoring  dashboard  40 
4  

## Page 7

US16  Failure-safe  rejection  40 US17  Administrative  demo  controls  41 B.5  Interfaces  constraints  and  unresolved  design  details  41 
Appendix  C  Individual  UML  and  ER  Diagrams  42 
Conversational  Shopping  Agent  43 
Merchant  and  Cart  48 
Secure  Wallet  and  AP2  Mandates  53 
Audit  Transaction  and  Monitoring  58 
Mock  Bank  and  Payment  63 
Appendix  D  UI  Prototype  Screens  68 
D.1  Shopper  workspace  68 
D.2  Shopping  activity  and  intent  guardrails  69 
D.3  Merchant  storefront  and  active  cart  70 
D.4  Merchant  inventory  and  order  administration  71 
D.5  Wallet  trusted  purchase  review  72 
D.6  Wallet  mandate  vault  and  verifier  73 
D.7  Mock  Bank  account  and  digital  receipts  74 
D.8  Mock  Bank  authorization  and  ledger  75 
D.9  Audit  trace  timeline  76 
D.10  Audit  health  and  failure  rejections  77 
D.11  Shared  administrative  demo  controls  78 
Appendix  E  Remaining  Work  and  Evaluation  Plan  79 
E.1  Work  allocation  and  remaining  milestones  79 
E.2  Functional  and  failure  scenarios  80 
E.3  Quality  targets  and  recording  results  81 
 
5  

## Page 8

List  of  Figures
 
Figure  5.1:  Proposed  component  architecture  from  the  existing  model  16 Figure  C.1:  Conversational  Shopping  Agent  use  case  diagram  43 Figure  C.2:  Conversational  Shopping  Agent  entity  relationship  diagram  44 Figure  C.3:  Conversational  Shopping  Agent  activity  diagram  45 Figure  C.4:  Conversational  Shopping  Agent  sequence  diagram  46 Figure  C.5:  Conversational  Shopping  Agent  class  diagram  47 Figure  C.6:  Merchant  and  Cart  use  case  diagram  48 Figure  C.7:  Merchant  and  Cart  entity  relationship  diagram  49 Figure  C.8:  Merchant  and  Cart  activity  diagram  50 Figure  C.9:  Merchant  and  Cart  sequence  diagram  51 Figure  C.10:  Merchant  and  Cart  class  diagram  52 Figure  C.11:  Secure  Wallet  and  AP2  Mandates  use  case  diagram  53 Figure  C.12:  Secure  Wallet  and  AP2  Mandates  entity  relationship  diagram  54 Figure  C.13:  Secure  Wallet  and  AP2  Mandates  activity  diagram  55 Figure  C.14:  Secure  Wallet  and  AP2  Mandates  sequence  diagram  56 Figure  C.15:  Secure  Wallet  and  AP2  Mandates  class  diagram  57 Figure  C.16:  Audit  Transaction  and  Monitoring  use  case  diagram  58 Figure  C.17:  Audit  Transaction  and  Monitoring  entity  relationship  diagram  59 Figure  C.18:  Audit  Transaction  and  Monitoring  activity  diagram  60 Figure  C.19:  Audit  Transaction  and  Monitoring  sequence  diagram  61 Figure  C.20:  Audit  Transaction  and  Monitoring  class  diagram  62 Figure  C.21:  Mock  Bank  and  Payment  use  case  diagram  63 Figure  C.22:  Mock  Bank  and  Payment  entity  relationship  diagram  64 Figure  C.23:  Mock  Bank  and  Payment  activity  diagram  65 Figure  C.24:  Mock  Bank  and  Payment  sequence  diagram  66 Figure  C.25:  Mock  Bank  and  Payment  class  diagram  67 Figure  D.1:  Earlier  Shopper  workspace  mockup  and  enlarged  detail  68 Figure  D.2:  Earlier  Shopping  activity  and  intent  mockup  and  enlarged  detail  69 Figure  D.3:  Earlier  Merchant  storefront  and  active  cart  mockup  and  enlarged  detail  70 Figure  D.4:  Earlier  Merchant  inventory  and  orders  mockup  and  enlarged  detail  71 Figure  D.5:  Earlier  Wallet  trusted  review  mockup  and  enlarged  detail  72 Figure  D.6:  Earlier  Wallet  mandate  and  verifier  mockup  and  enlarged  detail  73 
6  

## Page 9

Figure  D.7:  Earlier  Mock  Bank  accounts  and  receipts  mockup  and  enlarged  detail  74 Figure  D.8:  Earlier  Mock  Bank  authorization  and  ledger  mockup  and  enlarged  detail  75 Figure  D.9:  Earlier  Audit  trace  timeline  mockup  and  enlarged  detail  76 Figure  D.10:  Earlier  Audit  health  and  rejection  mockup  and  enlarged  detail  77 Figure  D.11:  Earlier  shared  administration  controls  mockup  and  enlarged  detail  78  
7  

## Page 10

List  of  Tables
 
Table  2.1:  Related  approaches  and  relevance  to  AgentPay  Nexus  5 Table  3.1:  Planned  development  and  testing  tools  9 Table  5.1:  Component  responsibility  and  requirement  traceability  14 Table  6.1:  Earlier  and  current  interface  prototype  coverage  20 Table  7.1:  Current  project  status  and  remaining  evidence  24 Table  B.1:  Functional  requirement  baseline  34 Table  B.2:  Non  functional  requirement  baseline  36 Table  E.1:  Remaining  development  and  reporting  plan  79 Table  E.2:  Proposed  evaluation  scenarios  and  expected  results  80  
 
8  

## Page 11

Chapter  1  
Introduction
 
to
 
AgentPay
 
Nexus
 
1.1  Introduction  
AgentOps,  Group  30,  is  developing  AgentPay  Nexus  as  a  Level  2  software  project  at  
the
 
Faculty
 
of
 
Information
 
Technology,
 
University
 
of
 
Moratuwa,
 
with
 
WSO2
 
as
 
the
 
industry
 
mentor
 
organization.
 
The
 
proposed
 
reference
 
application
 
takes
 
a
 
shopper
 
from
 
a
 
purchase
 
request
 
to
 
a
 
simulated
 
payment
 
outcome.
 
Before
 
payment,
 
the
 
shopper
 
must
 
review
 
the
 
exact
 
checkout
 
through
 
a
 
trusted
 
Wallet
 
interface.
 
The
 
final
 
proposal
 
defines
 
the
 
scope,
 
objectives
 
and
 
component
 
ownership
 
[2].
 
1.2  Background  and  motivation  
In  the  Shopper  workspace  prototype,  a  request  for  an  in-stock  wireless  headset  under  
$150
 
leads
 
to
 
a
 
sample
 
$128
 
offer
 
from
 
TechZone
 
LK.
 
Selecting
 
this
 
offer
 
still
 
leaves
 
a
 
separate
 
decision:
 
whether
 
to
 
authorize
 
that
 
exact
 
purchase.
 
AgentPay
 
Nexus
 
places
 
this
 
decision
 
in
 
the
 
Secure
 
Wallet,
 
where
 
the
 
shopper
 
reviews
 
the
 
merchant,
 
item,
 
quantity,
 
amount,
 
expiry
 
and
 
constraints
 
before
 
approving
 
or
 
rejecting
 
it
 
[2].
 
The  Agentic  Payment  Protocol  (AP2)  links  checkout  and  payment  authorization  
through
 
verifiable
 
evidence.
 
Agent2Agent
 
(A2A)
 
and
 
the
 
Model
 
Context
 
Protocol
 
(MCP)
 
address
 
communication
 
and
 
tool
 
access
 
[1,
 
6,
 
8].
 
In
 
AgentPay
 
Nexus,
 
the
 
Shopping
 
Agent
 
may
 
interpret
 
a
 
request
 
and
 
obtain
 
product
 
information,
 
but
 
Merchant
 
code
 
must
 
check
 
price
 
and
 
stock,
 
and
 
Bank
 
code
 
must
 
check
 
funds
 
and
 
limits.
 
The
 
proposal
 
requires
 
these
 
decisions
 
to
 
remain
 
deterministic,
 
so
 
a
 
model
 
response
 
cannot
 
override
 
a
 
failed
 
check
 
[2].
 
1.3  Problem  and  project  scope  
Once  the  shopper  approves  a  checkout,  its  terms  must  remain  bound  to  the  payment  
request.
 
A
 
changed
 
price
 
requires
 
renewed
 
Wallet
 
review.
 
Expired
 
or
 
altered
 
evidence,
 
or
 
insufficient
 
funds,
 
must
 
produce
 
a
 
rejection
 
or
 
decline
 
that
 
the
 
shopper
 
can
 
understand.
 
A
 
retry
 
needs
 
different
 
handling:
 
the
 
Bank
 
must
 
avoid
 
another
 
debit
 
or
 
ledger
 
entry,
 
while
 
the
 
Merchant
 
must
 
avoid
 
completing
 
the
 
order
 
again.
 
The
 
design
 
links
 
the
 
original
 
shopping
 
request,
 
checkout
 
and
 
payment
 
result
 
through
 
identifiers
 
1  

## Page 12

and  audit  events  so  that  the  team  can  trace  where  a  purchase  was  accepted  or  stopped  
[2].
 
The  baseline  scope  covers  product  discovery,  current  price  and  stock  validation,  
checkout
 
creation,
 
explicit
 
Wallet
 
approval,
 
signed
 
evidence,
 
mock
 
authorization,
 
receipts,
 
order
 
completion
 
and
 
searchable
 
audit
 
records.
 
All
 
identities,
 
products,
 
payment
 
credentials
 
and
 
funds
 
are
 
simulated.
 
Live
 
banking,
 
real
 
money
 
movement
 
and
 
production
 
payment
 
certification
 
are
 
excluded.
 
Purchases
 
without
 
the
 
user
 
present
 
remain
 
a
 
stretch
 
goal
 
after
 
the
 
human-present
 
baseline
 
has
 
been
 
accepted.
 
1.4  Aim  and  objectives  
The  aim  is  to  develop  a  secure  agent  assisted  payment  reference  system  using  the  
Agentic
 
Payment
 
Protocol,
 
web
 
services
 
and
 
deterministic
 
validation
 
to
 
preserve
 
user
 
control
 
and
 
traceable
 
authorization
 
from
 
shopping
 
intent
 
to
 
receipt
 
[2].
 
O1  Study  agentic  commerce,  related  approaches,  stakeholder  needs  and  payment  
failure
 
scenarios.
 
O2  Evaluate  the  relevant  protocols  and  supporting  technologies,  define  versioned  
interfaces
 
and
 
complete
 
the
 
system
 
design.
 
O3  Implement  and  integrate  the  five  components,  evidence  chain  and  automated  
build,
 
test
 
and
 
deployment
 
pipeline.
 
O4  Evaluate  functional  correctness,  security,  reliability,  performance  and  usability  
against
 
defined
 
acceptance
 
criteria.
 
O5  Complete  the  reports,  contribution  records,  deployment  guide  and  final  
demonstration.
 
1.5  Proposed  solution  and  interim  position  
The  proposed  flow  starts  with  the  Shopping  Agent  obtaining  product  information  
from
 
Merchant
 
and
 
handing
 
the
 
selected
 
checkout
 
to
 
Wallet
 
for
 
review.
 
Wallet
 
provides
 
the
 
approval
 
screen
 
and
 
prepares
 
payment
 
evidence
 
for
 
the
 
approved
 
checkout.
 
The
 
Mock
 
Bank
 
owns
 
account
 
and
 
payment
 
checks;
 
Merchant
 
must
 
validate
 
the
 
returned
 
result
 
before
 
completing
 
the
 
order.
 
Every
 
component
 
submits
 
its
 
outcome
 
to
 
Audit.
 
The
 
selected
 
stack
 
uses
 
React
 
and
 
TypeScript
 
for
 
the
 
frontend,
 
2  

## Page 13

Python  services  and  PostgreSQL  for  storage.  Choreo  remains  the  proposed  primary  
deployment
 
environment,
 
with
 
Docker
 
Compose
 
as
 
the
 
fallback
 
[2].
 
At  this  interim  stage,  the  available  artefacts  are  the  requirements,  corrected  UML  
models,
 
eleven
 
earlier
 
HTML
 
and
 
Google
 
Stitch
 
interface
 
screens,
 
and
 
a
 
newer
 
interactive
 
Figma
 
design.
 
The
 
earlier
 
set
 
remains
 
evidence
 
of
 
the
 
first
 
browser-based
 
prototype.
 
The
 
Figma
 
work
 
expands
 
the
 
design
 
to
 
fifteen
 
active
 
core
 
screens
 
arranged
 
under
 
six
 
module-oriented
 
flows,
 
with
 
one
 
application
 
shell,
 
a
 
collapsible
 
sidebar,
 
revised
 
approval
 
and
 
payment-pending
 
states,
 
negative-case
 
previews,
 
and
 
consolidated
 
administration
 
controls.
 
These
 
interfaces
 
support
 
design
 
review
 
and
 
demonstration
 
planning;
 
they
 
do
 
not
 
demonstrate
 
persistent
 
transactions
 
or
 
connected
 
backend
 
services.
 
Database
 
implementation,
 
service
 
integration
 
and
 
measured
 
testing
 
remain
 
unfinished.
 
1.6  Report  structure  
Chapter  2  reviews  related  approaches,  and  Chapter  3  explains  the  selected  
technologies
 
and
 
development
 
method.
 
Chapter
 
4
 
follows
 
the
 
proposed
 
purchase
 
journey.
 
Chapter
 
5
 
relates
 
the
 
requirements
 
to
 
component
 
responsibilities
 
and
 
the
 
individual
 
design
 
models.
 
Chapter
 
6
 
examines
 
the
 
interface
 
prototypes
 
and
 
their
 
implementation
 
limits.
 
Chapter
 
7
 
discusses
 
progress
 
and
 
the
 
remaining
 
work.
 
Appendices
 
A
 
to
 
E
 
contain
 
individual
 
contribution
 
statements,
 
requirements
 
and
 
user
 
stories,
 
individual
 
UML
 
and
 
ER
 
diagrams,
 
interface
 
figures
 
and
 
the
 
evaluation
 
plan.
 
1.7  Summary  
AgentPay  Nexus  addresses  approval  and  traceability  in  a  simulated  purchase  
involving
 
several
 
services.
 
The
 
interim
 
requirements,
 
models
 
and
 
prototypes
 
describe
 
the
 
intended
 
behavior,
 
while
 
integrated
 
execution
 
remains
 
to
 
be
 
developed.
 
Chapter
 
2
 
reviews
 
the
 
payment
 
and
 
communication
 
approaches
 
used
 
to
 
inform
 
these
 
decisions.
 
3  

## Page 14

Chapter  2  
Related
 
Approaches
 
to
 
Agentic
 
Commerce
 
2.1  Introduction  
Finding  a  product  is  only  one  part  of  a  purchase:  the  system  must  also  exchange  
checkout
 
information,
 
obtain
 
consent,
 
process
 
payment
 
and
 
explain
 
the
 
result.
 
This
 
review
 
examines
 
how
 
existing
 
approaches
 
address
 
these
 
tasks
 
and
 
what
 
they
 
contribute
 
to
 
AgentPay
 
Nexus.
 
The
 
comparison
 
helps
 
determine
 
which
 
responsibilities
 
belong
 
to
 
the
 
Shopping
 
Agent,
 
Merchant,
 
Wallet,
 
Mock
 
Bank
 
and
 
Audit
 
components.
 
2.2  Payment  authorization  and  evidence  
Version  0.2  of  the  Agentic  Payment  Protocol  defines  participant  roles,  checkout  and  
payment
 
mandates,
 
receipts
 
and
 
verification
 
responsibilities
 
[6].
 
It
 
distinguishes
 
a
 
trusted
 
consent
 
surface
 
and
 
requires
 
deterministic
 
verification
 
and
 
processing.
 
This
 
is
 
relevant
 
to
 
the
 
project
 
because
 
payment
 
authority
 
must
 
remain
 
tied
 
to
 
the
 
checkout
 
the
 
shopper
 
approved.
 
Catalogue
 
behavior,
 
account
 
simulation,
 
persistence
 
and
 
monitoring
 
still
 
need
 
to
 
be
 
designed
 
and
 
implemented
 
within
 
the
 
application.
 
OpenAI  describes  the  Agentic  Commerce  Protocol  as  a  way  for  agents  and  merchants  
to
 
exchange
 
purchase
 
information,
 
with
 
the
 
merchant
 
handling
 
the
 
order
 
and
 
payment
 
[9].
 
This
 
division
 
helps
 
explain
 
why
 
conversational
 
assistance
 
should
 
not
 
take
 
over
 
merchant
 
responsibilities.
 
AgentPay
 
Nexus
 
uses
 
a
 
separate
 
Mock
 
Bank
 
and
 
Audit
 
service
 
to
 
expose
 
payment
 
verification
 
and
 
outcomes
 
for
 
academic
 
review,
 
within
 
a
 
simulated
 
purchase
 
environment.
 
The  x402  specification  concerns  payment  for  access  to  resources  [14].  It  is  useful  
when
 
considering
 
verification
 
and
 
replay
 
controls,
 
but
 
its
 
resource-payment
 
setting
 
differs
 
from
 
the
 
retail
 
checkout
 
selected
 
for
 
this
 
project.
 
AgentPay
 
Nexus
 
focuses
 
on
 
reviewing
 
an
 
exact
 
purchase
 
before
 
payment.
 
Cryptocurrency
 
settlement
 
and
 
a
 
facilitator
 
service
 
are
 
outside
 
the
 
baseline
 
scope.
 
2.3  Agent  communication  and  tool  access  
Agent2Agent  defines  communication  and  task-management  mechanisms  between  
agents
 
[1].
 
The
 
Model
 
Context
 
Protocol
 
defines
 
how
 
model-based
 
applications
 
access
 
4  

## Page 15

contextual  information  and  tools  [8].  These  are  proposed  integration  options  for  
AgentPay
 
Nexus,
 
where
 
the
 
Shopping
 
Agent
 
needs
 
bounded
 
access
 
to
 
other
 
services.
 
They
 
do
 
not
 
replace
 
the
 
Wallet
 
approval
 
step,
 
Bank
 
balance
 
checks
 
or
 
constraints
 
on
 
transaction
 
state.
 
2.4  Comparison  and  design  implications  
Table  2.1  compares  the  purposes  of  these  approaches  and  explains  their  relevance  to  
the
 
project.
 
This
 
is
 
a
 
qualitative
 
comparison
 
of
 
the
 
cited
 
specifications
 
and
 
documentation.
 
No
 
benchmark
 
of
 
their
 
production
 
systems
 
has
 
been
 
conducted,
 
and
 
the
 
comparison
 
does
 
not
 
establish
 
that
 
those
 
systems
 
lack
 
a
 
capability.
 
Table  2.1:  Related  approaches  and  relevance  to  AgentPay  Nexus  
Approach  Relevant  capability  Project  implication  
AP2  specification  [6]  
Checkout  and  payment  evidence;  role-specific  verification.  
Use  linked  evidence  and  a  trusted  approval  surface.  
AP2  repository  examples  [6]  
Reference  material  for  protocol  use  and  sample  flows.  
Adapt  concepts;  do  not  claim  a  completed  SDK  integration.  
Agentic  Commerce  Protocol  [9]  
Agent  and  merchant  checkout  interaction.  
Keep  merchant  order  responsibility  explicit.  
x402  specification  [14]  
Payment  verification  for  resource  access.  
Compare  verification  concerns  without  adopting  its  settlement  model.  
A2A  and  MCP  [1,  8]  
Agent  task  exchange  and  tool/context  integration.  
Use  only  where  needed;  preserve  deterministic  service  controls.  
2.5  Identified  project  need  
AgentPay  Nexus  aims  to  bring  purchase  review,  mock  payment  and  correlated  audit  
information
 
into
 
one
 
five-component
 
reference
 
application.
 
An
 
evaluator
 
should
 
be
 
able
 
to
 
follow
 
a
 
request
 
from
 
the
 
conversation
 
to
 
approval
 
and
 
receipt,
 
or
 
identify
 
the
 
rejection
 
that
 
stopped
 
it.
 
The
 
current
 
models
 
and
 
prototypes
 
describe
 
this
 
integration
 
goal;
 
the
 
integrated
 
application
 
has
 
not
 
yet
 
demonstrated
 
it.
 
The
 
project
 
does
 
not
 
propose
 
a
 
new
 
payment
 
protocol.
 
5  

## Page 16

The  reviewed  approaches  also  help  define  the  boundary  between  assistance  and  
authority.
 
The
 
Shopping
 
Agent
 
can
 
interpret
 
a
 
request
 
and
 
recommend
 
a
 
product,
 
but
 
a
 
recommendation
 
cannot
 
serve
 
as
 
payment
 
approval.
 
In
 
the
 
proposed
 
design,
 
the
 
Wallet
 
remains
 
the
 
trusted
 
review
 
surface.
 
Deterministic
 
services
 
check
 
stock,
 
evidence,
 
balances
 
and
 
permitted
 
state
 
changes.
 
2.6  Summary  
The  review  separates  payment  evidence,  agent  communication  and  merchant  checkout  
responsibilities.
 
These
 
distinctions
 
support
 
the
 
project
 
decisions
 
on
 
explicit
 
consent
 
and
 
component
 
ownership.
 
Chapter
 
3
 
explains
 
the
 
technologies
 
selected
 
to
 
implement
 
those
 
responsibilities.
 
6  

## Page 17

Chapter  3  
Technologies
 
and
 
Development
 
Method
 
3.1  Introduction  
AgentPay  Nexus  needs  five  components  to  exchange  information,  verify  evidence  and  
update
 
transaction
 
state
 
consistently.
 
This
 
chapter
 
explains
 
how
 
the
 
technologies
 
selected
 
in
 
the
 
proposal
 
support
 
those
 
tasks.
 
The
 
earlier
 
HTML
 
screens
 
provide
 
the
 
first
 
interface
 
reference,
 
while
 
the
 
newer
 
Figma
 
design
 
provides
 
the
 
current
 
interaction
 
structure.
 
The
 
selected
 
frontend,
 
services
 
and
 
database
 
have
 
not
 
yet
 
been
 
integrated.
 
3.2  Frontend  and  user  interaction  
React  provides  reusable  interface  components,  while  TypeScript  adds  static  typing  [7,  
12].
 
Both
 
fit
 
recurring
 
elements
 
in
 
AgentPay
 
Nexus,
 
including
 
checkout
 
summaries,
 
payment
 
states
 
and
 
audit
 
records.
 
The
 
current
 
Figma
 
design
 
is
 
the
 
main
 
visual
 
and
 
interaction
 
reference:
 
six
 
module-oriented
 
flows
 
use
 
a
 
consistent
 
application
 
shell
 
and
 
collapsible
 
sidebar
 
across
 
fifteen
 
active
 
core
 
screens.
 
Tailwind
 
CSS
 
remains
 
the
 
selected
 
styling
 
approach.
 
The
 
eleven
 
earlier
 
HTML
 
and
 
Google
 
Stitch
 
screens
 
remain
 
useful
 
implementation
 
references,
 
but
 
they
 
do
 
not
 
represent
 
the
 
latest
 
Figma
 
state.
 
Discovery,  approval  and  payment  do  not  necessarily  finish  at  the  same  time,  so  the  
interface
 
needs
 
to
 
show
 
progress
 
as
 
service
 
states
 
change.
 
The
 
revised
 
Figma
 
flow
 
separates
 
explicit
 
Wallet
 
approval,
 
payment
 
pending,
 
and
 
resolved
 
outcomes.
 
Its
 
exception
 
previews
 
cover
 
changed
 
terms,
 
insufficient
 
funds,
 
expiry,
 
invalid
 
signatures
 
and
 
repeated
 
requests.
 
WebSockets
 
and,
 
where
 
appropriate,
 
server-sent
 
events
 
remain
 
planned
 
for
 
authoritative
 
updates.
 
Once
 
integrated,
 
each
 
status
 
must
 
identify
 
the
 
responsible
 
service
 
rather
 
than
 
assume
 
success
 
after
 
a
 
prototype
 
interaction.
 
3.3  Backend  validation  and  storage  
FastAPI  supports  typed  requests  and  OpenAPI  documentation  for  Python  services  [5],  
and
 
Pydantic
 
supplies
 
typed
 
data
 
validation
 
[11].
 
These
 
facilities
 
suit
 
the
 
planned
 
versioned
 
request
 
and
 
response
 
models.
 
They
 
check
 
data
 
structure,
 
but
 
service
 
logic
 
must
 
still
 
verify
 
signatures,
 
unchanged
 
checkout
 
terms
 
and
 
sufficient
 
funds.
 
A
 
request
 
that
 
fits
 
the
 
schema
 
is
 
not
 
automatically
 
authorized.
 
7  

## Page 18

PostgreSQL  is  selected  for  transactional  application  data.  Its  transaction  isolation  
facilities
 
are
 
relevant
 
when
 
requests
 
compete
 
to
 
update
 
a
 
balance
 
or
 
inventory
 
[10].
 
AgentPay
 
Nexus
 
needs
 
atomic
 
state
 
changes
 
and
 
suitable
 
uniqueness
 
constraints,
 
particularly
 
for
 
payment
 
retries.
 
The
 
physical
 
schema,
 
ownership
 
of
 
keys
 
and
 
transaction
 
boundaries
 
still
 
need
 
to
 
be
 
agreed.
 
The
 
entity
 
relationship
 
models
 
describe
 
conceptual
 
data
 
rather
 
than
 
an
 
existing
 
database.
 
3.4  Protocol  and  security  boundaries  
AP2  provides  the  payment-evidence  reference.  A2A  and  MCP  are  proposed  for  agent  
communication
 
and
 
controlled
 
tool
 
access
 
[1,
 
6,
 
8].
 
Protocol
 
and
 
schema
 
versions
 
must
 
be
 
pinned
 
before
 
implementation;
 
a
 
protocol
 
name
 
in
 
a
 
diagram
 
does
 
not
 
identify
 
an
 
installed
 
dependency.
 
Deterministic
 
exchanges
 
can
 
use
 
REST
 
and
 
JSON
 
where
 
an
 
agent
 
protocol
 
is
 
unnecessary.
 
The  proposed  security  controls  use  OpenID  Connect,  OAuth  2.0,  role  restrictions  and  
signed
 
evidence.
 
Mock
 
participants
 
still
 
need
 
permission
 
checks
 
for
 
protected
 
functions.
 
Before
 
requesting
 
approval,
 
the
 
Wallet
 
must
 
display
 
the
 
merchant,
 
item,
 
amount,
 
expiry
 
and
 
constraints.
 
If
 
those
 
terms
 
change,
 
the
 
shopper
 
must
 
review
 
them
 
again.
 
Secrets
 
and
 
complete
 
credentials
 
must
 
stay
 
out
 
of
 
source
 
control
 
and
 
audit
 
logs.
 
3.5  Deployment  and  observability  
WSO2  Choreo  is  the  proposed  primary  deployment  environment,  subject  to  the  access  
and
 
tools
 
available
 
through
 
the
 
industry
 
mentor.
 
Its
 
product
 
brief
 
describes
 
deployment,
 
delivery
 
pipelines
 
and
 
observability
 
[13].
 
These
 
capabilities
 
are
 
relevant
 
to
 
operating
 
the
 
five
 
services
 
and
 
inspecting
 
their
 
behavior.
 
Deployment
 
has
 
not
 
been
 
completed
 
at
 
this
 
stage.
 
Docker  Compose  defines  and  runs  multi-container  applications  [4].  It  is  the  selected  
mechanism
 
for
 
local
 
integration
 
and
 
fallback
 
operation.
 
Each
 
component
 
owner
 
is
 
expected
 
to
 
provide
 
a
 
container
 
definition,
 
health
 
endpoint
 
and
 
audit
 
integration.
 
A
 
shared
 
trace
 
identifier
 
will
 
connect
 
service
 
events
 
to
 
the
 
same
 
purchase
 
journey.
 
3.6  Iterative  development  and  collaboration  
The  proposal  adopts  iterative  development  so  that  the  team  can  review  interfaces  and  
trust
 
boundaries
 
as
 
the
 
components
 
are
 
connected.
 
This
 
follows
 
the
 
Agile
 
emphasis
 
on
 
frequent
 
delivery
 
and
 
adaptation
 
[3].
 
For
 
AgentPay
 
Nexus,
 
the
 
planned
 
sequence
 
8  

## Page 19

starts  with  a  valid  purchase,  followed  by  rejection  and  retry  cases.  Completed  sprints  
or
 
an
 
established
 
Scrum
 
process
 
are
 
not
 
documented
 
at
 
this
 
stage.
 
Git,  issue  tracking  and  reviews  will  record  component  ownership  and  changes.  
Owners
 
are
 
responsible
 
for
 
service
 
logic,
 
interfaces,
 
data
 
design,
 
tests
 
and
 
documentation,
 
while
 
integration
 
remains
 
shared
 
work.
 
Approval
 
evidence,
 
payment
 
results,
 
trace
 
identifiers
 
and
 
retries
 
require
 
particular
 
attention
 
during
 
contract
 
review.
 
A
 
simulated
 
frontend
 
interaction
 
must
 
remain
 
distinguishable
 
from
 
a
 
backend
 
control
 
that
 
has
 
been
 
implemented
 
and
 
tested.
 
Table  3.1  summarizes  the  selected  test  tools  and  intended  evidence.  They  remain  part  
of
 
the
 
implementation
 
and
 
evaluation
 
plan.
 
The
 
proposal
 
assumes
 
a
 
Windows
 
or
 
Linux
 
development
 
computer
 
with
 
at
 
least
 
8
 
GB
 
of
 
memory,
 
with
 
16
 
GB
 
recommended,
 
internet
 
access
 
and
 
the
 
selected
 
development
 
tools.
 
Language-model
 
availability
 
and
 
cost
 
still
 
need
 
confirmation
 
[2].
 
These
 
are
 
proposed
 
resources,
 
not
 
a
 
record
 
of
 
a
 
measured
 
test
 
environment.
 
Table  3.1:  Planned  development  and  testing  tools  
Area  Selected  tools  Intended  evidence  
Backend  pytest,  httpx,  Ruff,  mypy  
Validation,  API,  integration  and  type  checks.  
Frontend  
Vitest,  React  Testing  Library,  TypeScript,  ESLint  
Component  behavior  and  consistent  states.  
End  to  end  Playwright;  Postman/Newman  
Repeatable  purchase  and  rejection  journeys.  
Performance  Locust  
Non-language-model  request  latency  under  25  concurrent  users.  
Security  
OWASP  ZAP  and  negative  evidence  fixtures  
Unauthorized,  altered,  expired  and  repeated  request  rejection.  
Operations  
Docker  Compose,  Choreo  tools  and  structured  logs  
Repeatable  setup,  service  health  and  recovery  evidence.  
3.7  Summary  
The  selected  technologies  support  typed  interfaces,  explicit  validation  and  
transactional
 
state
 
changes.
 
The
 
development
 
plan
 
starts
 
with
 
agreed
 
contracts
 
and
 
9  

## Page 20

adds  behavior  through  successive  integration  steps.  Chapter  4  follows  the  purchase  
journey
 
to
 
explain
 
how
 
these
 
choices
 
fit
 
together.
 
10  

## Page 21

Chapter  4  
Proposed
 
Agent
 
Assisted
 
Payment
 
Approach
 
4.1  Introduction  
In  the  proposed  AgentPay  Nexus  journey,  the  Shopping  Agent  recommends  products,  
the
 
Wallet
 
obtains
 
approval
 
and
 
the
 
Mock
 
Bank
 
executes
 
the
 
simulated
 
payment.
 
This
 
chapter
 
follows
 
their
 
interactions
 
from
 
the
 
shopping
 
request
 
to
 
the
 
returned
 
result,
 
including
 
rejection
 
and
 
repeated
 
requests.
 
The
 
flow
 
describes
 
the
 
intended
 
design;
 
an
 
integrated
 
service
 
demonstration
 
has
 
not
 
yet
 
been
 
completed.
 
4.2  Users  inputs  and  outputs  
The  shopper  supplies  a  natural-language  request,  budget  and  other  constraints,  selects  
a
 
product,
 
and
 
accepts
 
or
 
rejects
 
the
 
exact
 
terms
 
in
 
the
 
Wallet.
 
Merchant
 
users
 
manage
 
the
 
catalogue
 
and
 
inventory.
 
Bank
 
users
 
inspect
 
mock
 
accounts
 
and
 
payment
 
decisions,
 
while
 
Audit
 
users
 
inspect
 
traces
 
and
 
failures.
 
Authorized
 
team
 
members
 
prepare
 
demonstration
 
scenarios
 
and
 
inspect
 
service
 
status
 
within
 
the
 
permissions
 
of
 
their
 
roles.
 
Inputs  include  purchase  intent,  product  selection,  checkout  evidence,  explicit  
approval,
 
mock
 
credential
 
selection,
 
payment
 
evidence
 
and
 
an
 
idempotency
 
key.
 
Outputs
 
include
 
catalogue
 
results,
 
a
 
checkout
 
summary,
 
an
 
approval
 
decision,
 
a
 
payment
 
receipt
 
or
 
structured
 
rejection,
 
an
 
order
 
confirmation
 
and
 
correlated
 
audit
 
information.
 
Sample
 
account
 
balances
 
and
 
products
 
shown
 
in
 
the
 
prototype
 
are
 
demonstration
 
data.
 
4.3  Normal  purchase  journey  
The  Shopping  Agent  records  the  request  and  constraints,  queries  the  Merchant  service  
and
 
presents
 
candidate
 
products.
 
Before
 
checkout,
 
the
 
Merchant
 
checks
 
current
 
price
 
and
 
stock
 
and
 
prepares
 
an
 
expiring
 
snapshot
 
with
 
merchant-signed
 
evidence.
 
That
 
evidence
 
describes
 
the
 
offer.
 
It
 
does
 
not
 
establish
 
that
 
the
 
shopper
 
has
 
approved
 
the
 
purchase.
 
The  Wallet  displays  the  exact  terms  and  records  an  explicit  decision.  Approval  must  
remain
 
bound
 
to
 
those
 
unchanged
 
terms
 
before
 
user-authorized
 
mandates
 
are
 
issued.
 
In
 
the
 
AP2
 
v0.2.0
 
human-present
 
flow,
 
the
 
Merchant
 
first
 
creates
 
and
 
signs
 
the
 
11  

## Page 22

Checkout  JWT.  The  Shopping  Agent  uses  that  JWT  to  assemble  the  closed  Checkout  
Mandate
 
and
 
Payment
 
Mandate
 
content.
 
The
 
Wallet
 
acts
 
as
 
the
 
Trusted
 
Surface
 
that
 
displays
 
the
 
content
 
and
 
obtains
 
user-authorized
 
signatures.
 
The
 
Merchant
 
then
 
verifies
 
the
 
CheckoutMandate
 
against
 
its
 
Checkout
 
JWT,
 
while
 
the
 
relevant
 
payment-side
 
roles
 
verify
 
the
 
PaymentMandate
 
[6].
 
The
 
user
 
credential
 
or
 
protected
 
Agent
 
Provider
 
key
 
used
 
for
 
signing
 
remains
 
to
 
be
 
confirmed
 
with
 
the
 
team
 
or
 
WSO2,
 
so
 
this
 
report
 
does
 
not
 
claim
 
complete
 
AP2
 
conformance.
 
The  Mock  Bank  verifies  the  payment  evidence  and  classifies  the  idempotency  key.  A  
new
 
request
 
proceeds
 
to
 
account-status,
 
balance
 
and
 
limit
 
checks.
 
Successful
 
authorization
 
records
 
one
 
decision,
 
debit,
 
ledger
 
entry
 
and
 
receipt.
 
The
 
Merchant
 
then
 
validates
 
the
 
result
 
and
 
its
 
checkout
 
binding
 
before
 
completing
 
the
 
order
 
and
 
changing
 
inventory.
 
Each
 
component
 
emits
 
an
 
audit
 
event
 
that
 
records
 
its
 
outcome.
 
4.4  Failure  rejection  and  idempotency  
Rejected  approval,  expired  evidence  or  changed  terms  must  stop  payment  processing  
and
 
return
 
a
 
clear
 
result.
 
Changed
 
checkout
 
terms
 
require
 
another
 
Wallet
 
review.
 
Even
 
valid
 
evidence
 
can
 
lead
 
to
 
a
 
decline
 
if
 
the
 
account
 
is
 
restricted,
 
has
 
insufficient
 
funds
 
or
 
exceeds
 
a
 
limit.
 
These
 
unsuccessful
 
outcomes
 
must
 
be
 
returned
 
and
 
audited,
 
just
 
as
 
success
 
is.
 
The  Bank  compares  both  the  idempotency  key  and  request  data.  A  repeated  key  with  
matching
 
data
 
returns
 
the
 
stored
 
outcome
 
without
 
executing
 
payment
 
again.
 
The
 
same
 
key
 
with
 
conflicting
 
data
 
is
 
rejected.
 
A
 
new
 
key
 
follows
 
normal
 
account
 
checks
 
and
 
authorization.
 
These
 
outcomes
 
are
 
alternatives.
 
The
 
Bank
 
Use
 
Case
 
model
 
therefore
 
represents
 
them
 
conditionally
 
instead
 
of
 
requiring
 
every
 
repeated
 
request
 
to
 
return
 
a
 
prior
 
result.
 
The  Merchant  also  needs  protection  against  repeated  delivery  of  a  successful  payment  
result.
 
Once
 
the
 
order
 
is
 
complete,
 
another
 
delivery
 
must
 
return
 
the
 
existing
 
completion
 
without
 
reducing
 
inventory
 
again.
 
Bank
 
protection
 
against
 
a
 
second
 
debit
 
cannot
 
by
 
itself
 
enforce
 
this
 
Merchant
 
rule.
 
A
 
replayed
 
outcome
 
may
 
be
 
pending,
 
declined
 
or
 
successful
 
and
 
must
 
be
 
displayed
 
with
 
its
 
recorded
 
meaning.
 
12  

## Page 23

4.5  Administrative  controls  and  audit  visibility  
FR-17  permits  authorized  team  members  to  reset  mock  data,  inspect  service  status  and  
prepare
 
reproducible
 
scenarios.
 
The
 
current
 
Figma
 
design
 
consolidates
 
these
 
controls
 
into
 
one
 
shared
 
administration
 
flow
 
with
 
demonstration
 
fixtures
 
A-F.
 
The
 
documented
 
set
 
combines
 
a
 
normal
 
purchase
 
with
 
negative
 
cases
 
covering
 
changed
 
terms,
 
insufficient
 
funds,
 
expiry,
 
invalid
 
signatures
 
and
 
duplicate
 
requests.
 
These
 
fixtures
 
are
 
design
 
previews
 
rather
 
than
 
executed
 
service
 
tests.
 
Their
 
position
 
in
 
shared
 
administration
 
does
 
not
 
make
 
Audit
 
responsible
 
for
 
every
 
reset;
 
each
 
state-changing
 
action
 
must
 
be
 
authorized
 
and
 
coordinated
 
with
 
the
 
component
 
that
 
owns
 
the
 
affected
 
data.
 
Source  components  submit  structured  events  to  Audit.  Audit  checks  the  required  
fields
 
and
 
persists
 
valid
 
records;
 
components
 
do
 
not
 
invoke
 
its
 
database
 
directly.
 
Events
 
contain
 
actor,
 
action,
 
time,
 
trace,
 
an
 
explicit
 
outcome
 
and
 
a
 
transaction
 
identifier
 
where
 
one
 
has
 
been
 
allocated.
 
The
 
dashboard
 
is
 
intended
 
to
 
explain
 
rejected
 
attempts
 
as
 
well
 
as
 
successful
 
journeys.
 
4.6  Summary  
The  purchase  design  requires  explicit  approval,  evidence  bound  to  the  checkout,  
one-time
 
execution
 
and
 
visible
 
rejection
 
outcomes.
 
Each
 
component
 
retains
 
responsibility
 
for
 
its
 
own
 
state.
 
Chapter
 
5
 
connects
 
these
 
rules
 
to
 
the
 
requirements
 
and
 
the
 
prepared
 
models.
 
13  

## Page 24

Chapter  5  
Requirements
 
Analysis
 
and
 
System
 
Design
 
5.1  Introduction  
The  design  assigns  responsibilities  to  five  components  and  identifies  the  interfaces  
between
 
them.
 
Requirement
 
identifiers
 
are
 
retained
 
from
 
the
 
proposal
 
so
 
that
 
the
 
design
 
can
 
be
 
traced
 
to
 
its
 
source.
 
Appendix
 
B
 
contains
 
the
 
requirements
 
and
 
user
 
stories.
 
Appendix
 
C
 
presents
 
the
 
25
 
individual
 
draw.io
 
diagrams,
 
grouped
 
by
 
member
 
and
 
component.
 
5.2  Requirements  and  acceptance  boundaries  
The  17  functional  requirements  cover  identity,  discovery,  checkout,  approval,  
evidence,
 
payments,
 
orders,
 
audit
 
and
 
administration.
 
The
 
13
 
non-functional
 
requirements
 
cover
 
security,
 
deterministic
 
controls,
 
auditability,
 
performance,
 
idempotency,
 
integrity,
 
recovery,
 
usability,
 
maintainability,
 
portability,
 
interoperability,
 
privacy
 
and
 
observability
 
[2].
 
They
 
define
 
what
 
the
 
completed
 
application
 
must
 
satisfy.
 
Their
 
inclusion
 
in
 
the
 
report
 
does
 
not
 
mean
 
that
 
the
 
targets
 
have
 
already
 
been
 
achieved.
 
Table  5.1  links  each  component  to  its  principal  requirements  and  interface  
dependencies.
 
Cross-cutting
 
requirements
 
such
 
as
 
identity,
 
audit
 
emission
 
and
 
failure-safe
 
rejection
 
apply
 
to
 
every
 
affected
 
component.
 
Table  5.1:  Component  responsibility  and  requirement  traceability  
Component  
Principal  requirements  
Main  dependencies  
Shopping  Agent  
FR-02,  FR-03,  FR-04,  FR-07  
Merchant  discovery;  Wallet  handoff;  Audit  events.  
Merchant  and  Cart  
FR-04,  FR-05,  FR-06,  FR-08,  FR-13  
Wallet  approval  evidence;  Bank  result;  Audit  events.  
Secure  Wallet  
FR-07,  FR-08,  FR-09,  FR-10  
Merchant  checkout;  Bank  processing;  Audit  events.  
Mock  Bank  
FR-10,  FR-11,  FR-12,  FR-16  
Wallet  evidence;  stored  result;  Merchant  result  handling.  
14  

## Page 25

Component  
Principal  requirements  
Main  dependencies  
Audit  and  Monitoring  
FR-14,  FR-15  
Events  and  health  information  from  all  components.  
Shared  administration  
FR-01,  FR-17  
Authorized  reset,  scenario  setup  and  health  inspection.  
5.3  Component  interactions  
Figure  5.1  shows  the  proposed  component  architecture.  The  Shopping  Agent  
coordinates
 
the
 
purchase
 
request
 
and
 
obtains
 
Merchant
 
product
 
information.
 
The
 
Merchant
 
owns
 
checkout
 
terms
 
and
 
order
 
state.
 
The
 
Wallet
 
provides
 
trusted
 
review
 
and
 
prepares
 
payment
 
evidence,
 
while
 
the
 
Bank
 
owns
 
simulated
 
authorization.
 
Audit
 
receives
 
events
 
from
 
every
 
component,
 
including
 
its
 
own
 
operational
 
events.
 
Trace
 
and
 
transaction
 
identifiers
 
link
 
these
 
exchanges
 
without
 
transferring
 
ownership
 
of
 
the
 
underlying
 
service
 
state.
 
The  Web  Client  and  identity  controls  support  the  five  component  areas.  The  
language-model
 
provider
 
sits
 
outside
 
the
 
system
 
boundary,
 
while
 
the
 
application
 
uses
 
its
 
proposed
 
adapter
 
for
 
intent
 
interpretation.
 
The
 
transaction
 
and
 
audit
 
stores
 
show
 
logical
 
responsibilities;
 
the
 
figure
 
does
 
not
 
confirm
 
separate
 
deployed
 
databases
 
or
 
a
 
finalized
 
physical
 
schema.
 
Dashed
 
arrows
 
indicate
 
that
 
the
 
source
 
uses
 
a
 
capability
 
of
 
the
 
target,
 
rather
 
than
 
the
 
order
 
in
 
which
 
messages
 
execute.
 
The
 
overview
 
condenses
 
labels
 
from
 
the
 
existing
 
component
 
model;
 
component
 
responsibilities
 
are
 
described
 
below.
 
15  

## Page 26

 Figure  5.1:  Proposed  component  architecture  from  the  existing  model  
16  


## Page 27

5.4  Component  design  responsibilities  
5.4.1  Conversational  Shopping  Agent  
The  Shopping  Agent  captures  the  request,  retains  intent  and  constraints,  obtains  
Merchant
 
product
 
information
 
and
 
streams
 
progress.
 
It
 
hands
 
the
 
selected
 
checkout
 
and
 
merchant
 
evidence
 
to
 
the
 
Wallet
 
for
 
review.
 
It
 
cannot
 
approve
 
on
 
the
 
shopper's
 
behalf
 
or
 
override
 
a
 
deterministic
 
rejection.
 
Its
 
data
 
concerns
 
sessions,
 
messages,
 
intent
 
and
 
orchestration
 
state;
 
authoritative
 
account
 
balances
 
belong
 
to
 
the
 
Bank.
 
5.4.2  Merchant  and  Cart  
The  Merchant  manages  products,  prices,  availability,  cart  selection,  checkout  
snapshots
 
and
 
completed
 
orders.
 
It
 
checks
 
price
 
and
 
stock
 
before
 
creating
 
or
 
approving
 
checkout
 
and
 
binds
 
the
 
approved
 
evidence
 
to
 
exact
 
terms.
 
A
 
received
 
payment
 
result
 
must
 
be
 
validated
 
before
 
the
 
order
 
is
 
completed.
 
Repeated
 
success
 
must
 
not
 
cause
 
another
 
stock
 
reduction.
 
The
 
Use
 
Case
 
model
 
represents
 
Wallet
 
and
 
Mock
 
Bank
 
as
 
separate
 
participating
 
systems.
 
5.4.3  Secure  Wallet  and  mandates  
The  Wallet  provides  trusted  purchase  review  and  mock  credential  selection.  It  records  
an
 
explicit
 
approval
 
or
 
rejection,
 
verifies
 
merchant
 
evidence
 
and
 
prepares
 
payment
 
evidence
 
only
 
for
 
a
 
valid
 
approved
 
checkout.
 
Its
 
conceptual
 
data
 
model
 
displays
 
a
 
shared
 
MANDATE
 
parent,
 
checkout
 
and
 
payment
 
subtypes,
 
and
 
signatures
 
that
 
refer
 
to
 
the
 
parent.
 
The
 
physical
 
tables
 
and
 
proposed
 
approval
 
foreign
 
key
 
still
 
require
 
team
 
agreement.
 
These
 
relationships
 
do
 
not
 
establish
 
a
 
deployed
 
schema.
 
5.4.4  Mock  Bank  and  Payment  
The  Mock  Bank  verifies  evidence  and  checks  mock  accounts  before  recording  
payment
 
decisions.
 
It
 
also
 
owns
 
idempotency,
 
approved
 
ledger
 
changes
 
and
 
receipts.
 
Atomic
 
key
 
claiming
 
and
 
request
 
comparison
 
distinguish
 
new
 
requests
 
from
 
matching
 
replays
 
and
 
conflicting
 
reuse.
 
The
 
Activity
 
and
 
Sequence
 
models
 
return
 
and
 
audit
 
rejection
 
and
 
decline
 
outcomes
 
as
 
well
 
as
 
success.
 
Repeated
 
requests
 
must
 
not
 
create
 
another
 
ledger
 
entry,
 
and
 
Merchant
 
must
 
separately
 
prevent
 
another
 
order
 
completion.
 
17  

## Page 28

5.4.5  Audit  Transaction  and  Monitoring  
Audit  accepts  service  events,  checks  required  information  and  appends  valid  records  
for
 
search
 
and
 
timeline
 
reconstruction.
 
The
 
AuditEvent
 
class
 
includes
 
an
 
explicit
 
outcome
 
attribute.
 
Health
 
monitoring
 
and
 
dashboard
 
functions
 
do
 
not
 
give
 
Audit
 
authority
 
to
 
change
 
Bank
 
balances
 
or
 
Merchant
 
inventory.
 
Administrative
 
resets
 
must
 
respect
 
the
 
permissions
 
and
 
state
 
ownership
 
of
 
the
 
affected
 
components.
 
5.5  Behavioral  and  structural  UML  models  
Use  Case  diagrams  show  the  responsibilities  of  each  component  and  its  participating  
actors.
 
An
 
include
 
relationship
 
points
 
to
 
mandatory
 
included
 
behavior.
 
A
 
guarded
 
extend
 
relationship
 
points
 
to
 
the
 
base
 
use
 
case
 
that
 
it
 
conditionally
 
extends.
 
The
 
Bank
 
model
 
separates
 
new-key
 
processing,
 
matching
 
replay
 
and
 
conflicting
 
reuse.
 
The
 
Merchant
 
model
 
retains
 
order
 
completion
 
after
 
validated
 
success.
 
Repeating
 
a
 
drawing
 
of
 
the
 
same
 
named
 
actor
 
does
 
not
 
create
 
a
 
new
 
identity.
 
Activity  diagrams  show  decisions  and  outcomes  within  a  process,  while  Sequence  
diagrams
 
show
 
messages
 
and
 
alternative
 
interactions
 
between
 
participants.
 
Class
 
diagrams
 
describe
 
proposed
 
domain
 
concepts
 
and
 
relationships.
 
Entity
 
relationship
 
diagrams
 
describe
 
conceptual
 
data
 
and
 
cardinalities.
 
Their
 
helper
 
operations
 
and
 
schema
 
attributes
 
are
 
design
 
candidates.
 
They
 
should
 
not
 
be
 
read
 
as
 
confirmed
 
API
 
endpoints
 
or
 
implemented
 
database
 
structures.
 
Appendix  C  presents  the  captioned  diagrams  in  member  order.  The  inserted  exports  
retain
 
readable
 
guards,
 
arrowheads
 
and
 
cardinalities,
 
while
 
the
 
editable
 
originals
 
are
 
retained
 
for
 
live
 
demonstration.
 
5.6  Interface  and  data  consistency  
The  services  need  consistent  identifiers  to  connect  discovery,  checkout,  approval,  
payment
 
and
 
audit
 
records
 
to
 
the
 
same
 
purchase.
 
Payment
 
evidence
 
must
 
remain
 
bound
 
to
 
the
 
approved
 
checkout
 
terms.
 
The
 
current
 
Figma
 
design
 
distinguishes
 
approval,
 
payment-pending,
 
declined,
 
rejected
 
and
 
replay
 
outcomes
 
across
 
its
 
module
 
flows.
 
These
 
labels
 
are
 
design
 
requirements;
 
before
 
integration,
 
the
 
team
 
still
 
needs
 
to
 
agree
 
payload
 
versions,
 
error
 
responses
 
and
 
the
 
service
 
state
 
that
 
drives
 
each
 
display.
 
The  data  design  must  prevent  approval  from  being  reused  for  changed  terms,  reject  
conflicting
 
key
 
reuse,
 
and
 
prevent
 
repeated
 
debits
 
or
 
order
 
completion.
 
Conceptual
 
18  

## Page 29

multiplicities  describe  the  intended  relationships.  Runtime  enforcement  will  require  
database
 
constraints,
 
transactions
 
and
 
integration
 
tests;
 
the
 
diagrams
 
alone
 
cannot
 
establish
 
it.
 
5.7  Summary  
The  requirements  and  component  models  define  who  owns  each  decision  and  state  
change.
 
They
 
provide
 
a
 
basis
 
for
 
implementation,
 
with
 
the
 
25
 
individual
 
diagrams
 
presented
 
in
 
Appendix
 
C.
 
Chapter
 
6
 
describes
 
how
 
the
 
interface
 
prototypes
 
present
 
the
 
same
 
purchase
 
journey.
 
19  

## Page 30

Chapter  6  
UI
 
Prototyping
 
and
 
Early
 
Implementation
 
6.1  Introduction  
The  interface  evidence  has  two  generations.  The  earlier  prototype  consists  of  eleven  
HTML
 
and
 
Google
 
Stitch
 
screens
 
with
 
sample
 
data
 
and
 
limited
 
local
 
interactions;
 
Appendix
 
D
 
retains
 
these
 
images
 
and
 
identifies
 
them
 
as
 
earlier
 
mockups.
 
The
 
current
 
interactive
 
Figma
 
design
 
is
 
documented
 
as
 
fifteen
 
active
 
core
 
screens
 
reached
 
through
 
six
 
module-oriented
 
flows.
 
It
 
uses
 
a
 
common
 
application
 
shell
 
and
 
collapsible
 
sidebar.
 
The
 
supplied
 
handoff
 
contains
 
only
 
the
 
earlier
 
PNG
 
exports,
 
so
 
fresh
 
current
 
Figma
 
frames
 
are
 
still
 
required
 
before
 
Appendix
 
D
 
can
 
visually
 
represent
 
the
 
latest
 
design.
 
6.2  Prototype  coverage  
Table  6.1  distinguishes  the  eleven  earlier  HTML  and  Google  Stitch  screens  from  the  
current
 
Figma
 
design.
 
The
 
fifteen-screen
 
total
 
refers
 
to
 
active
 
core
 
screens
 
in
 
the
 
newer
 
design,
 
while
 
the
 
older
 
count
 
refers
 
to
 
the
 
supplied
 
browser
 
prototype.
 
These
 
counts
 
describe
 
different
 
design
 
generations
 
and
 
should
 
not
 
be
 
combined.
 
Both
 
use
 
role
 
and
 
component
 
navigation,
 
but
 
the
 
current
 
Figma
 
work
 
adds
 
a
 
shared
 
collapsible
 
application
 
shell
 
and
 
consolidated
 
administration
 
flow.
 
Table  6.1:  Earlier  and  current  interface  prototype  coverage  
Area  
Earlier  HTML  and  Google  Stitch  evidence  
Current  Figma  design  coverage  
Shopping  Agent  
Shopper  workspace;  shopping  activity  and  intent  guardrails  
Shopping  module  flow  with  request,  product  and  Activity  views  in  the  shared  shell.  
Merchant  
Storefront  and  active  cart;  inventory  and  order  administration  
Merchant  module  flow  with  inventory,  orders  and  Storefront  views;  clearer  reservation  states.  
Wallet  
Trusted  purchase  review;  mandate  vault  and  verifier  
Wallet  module  flow  with  revised  approval,  payment-pending  and  evidence  views.  
20  

## Page 31

Area  
Earlier  HTML  and  Google  Stitch  evidence  
Current  Figma  design  coverage  
Bank  
Account  and  receipts;  authorization  and  ledger  
Bank  module  flow  with  authorization,  account,  receipt,  decline  and  replay  previews.  
Audit  
Trace  timeline;  health  and  failure  rejections  
Audit  module  flow  with  end-to-end  trace,  health  and  rejection  views.  
Shared  administration  
Demo  controls  and  scenario  simulator  
Consolidated  administration  flow  with  fixtures  A-F  and  guarded  reset  and  status  controls.  
6.3  Intended  user  interface  flow  
The  current  Figma  design  uses  one  application  shell  across  role  views,  with  a  
collapsible
 
sidebar
 
for
 
module
 
navigation
 
and
 
the
 
active
 
task
 
in
 
the
 
main
 
workspace.
 
In
 
Shopping,
 
request
 
capture
 
leads
 
to
 
catalogue
 
options
 
and
 
checkout
 
handoff;
 
the
 
activity
 
view
 
retains
 
intent
 
constraints
 
and
 
progress.
 
Merchant
 
views
 
distinguish
 
available
 
stock,
 
checkout
 
reservations
 
and
 
completed
 
orders.
 
A
 
changed-price
 
preview
 
shows
 
why
 
revised
 
terms
 
must
 
return
 
to
 
trusted
 
review
 
before
 
approval.
 
The  revised  Wallet  flow  presents  exact  terms,  payment  method,  expiry  and  security  
checks
 
before
 
approval,
 
then
 
separates
 
payment-pending
 
from
 
resolved
 
outcomes.
 
Bank
 
views
 
present
 
authorization,
 
account
 
and
 
receipt
 
information,
 
and
 
replay
 
states.
 
Audit
 
views
 
present
 
the
 
correlated
 
trace,
 
service
 
status
 
and
 
rejected
 
outcomes.
 
The
 
consolidated
 
administration
 
flow
 
uses
 
fixture
 
A
 
for
 
the
 
normal
 
journey
 
and
 
fixtures
 
B-F
 
for
 
documented
 
failure
 
previews,
 
allowing
 
the
 
demonstration
 
to
 
move
 
between
 
success
 
and
 
negative
 
cases
 
without
 
treating
 
those
 
previews
 
as
 
executed
 
backend
 
tests.
 
The  current  Figma  design  remains  interaction-design  evidence.  Merchant-signed  
evidence
 
before
 
consent
 
is
 
not
 
an
 
approved
 
CheckoutMandate,
 
and
 
technical
 
status
 
badges,
 
signatures,
 
service
 
health,
 
bank
 
balances
 
and
 
receipts
 
remain
 
illustrative
 
until
 
produced
 
by
 
integrated
 
services.
 
The
 
supplied
 
PNGs
 
are
 
earlier
 
Google
 
Stitch
 
exports
 
and
 
must
 
not
 
be
 
described
 
as
 
screenshots
 
of
 
the
 
current
 
Figma
 
design.
 
Fresh
 
exports
 
are
 
required
 
for
 
the
 
six
 
current
 
module
 
entry
 
frames
 
and
 
the
 
remaining
 
active
 
core
 
screens.
 
The
 
interfaces
 
do
 
not
 
resolve
 
the
 
signing-role
 
issue
 
discussed
 
in
 
Section
 
4.3.
 
21  

## Page 32

6.4  Existing  HTML  behavior  and  implementation  boundary  
The  earlier  exported  HTML  contains  markup,  styling  configuration,  sample  records  
and
 
limited
 
browser
 
interactions.
 
Controls
 
expand
 
detail
 
panels,
 
show
 
an
 
alert
 
when
 
a
 
candidate
 
changes,
 
simulate
 
approval
 
or
 
cancellation,
 
demonstrate
 
tampered
 
evidence
 
and
 
reset
 
local
 
screen
 
state.
 
The
 
newer
 
Figma
 
prototype
 
adds
 
linked
 
navigation
 
and
 
state
 
presentations
 
across
 
six
 
module-oriented
 
flows.
 
These
 
interactions
 
explain
 
the
 
intended
 
controls,
 
but
 
neither
 
prototype
 
generation
 
forms
 
a
 
connected
 
application
 
or
 
establishes
 
backend
 
behavior.
 
The  inspected  HTML  contains  no  backend  request  calls.  It  therefore  provides  no  
evidence
 
of
 
persistent
 
storage,
 
cryptographic
 
verification,
 
account
 
authorization,
 
append-only
 
audit
 
storage
 
or
 
measured
 
service
 
health.
 
Ledger
 
entries
 
and
 
receipts
 
shown
 
on
 
screen
 
are
 
sample
 
records.
 
They
 
cannot
 
be
 
used
 
as
 
proof
 
that
 
a
 
payment
 
was
 
executed.
 
The
 
frontend
 
simulations
 
still
 
need
 
to
 
be
 
connected
 
to
 
authoritative
 
service
 
responses.
 
Implementation  will  begin  by  translating  the  current  Figma  application  shell  and  
approved
 
screen
 
states
 
into
 
shared
 
React
 
and
 
TypeScript
 
components
 
while
 
agreeing
 
the
 
API
 
contracts.
 
The
 
services
 
can
 
then
 
establish
 
one
 
complete
 
purchase
 
path
 
against
 
mock
 
data.
 
Each
 
component
 
needs
 
deterministic
 
behavior
 
before
 
the
 
flow
 
is
 
integrated.
 
Explicit
 
approval,
 
payment-pending,
 
rejection
 
and
 
retry
 
states
 
must
 
remain
 
intact
 
as
 
prototype
 
interactions
 
are
 
replaced
 
with
 
authoritative
 
service
 
responses.
 
6.5  Prototype  review  observations  
The  newer  design  improves  consistency  through  shared  navigation,  a  collapsible  
sidebar,
 
clearer
 
approval
 
and
 
payment-pending
 
states,
 
separate
 
technical
 
inspection,
 
visible
 
rejection
 
outcomes,
 
and
 
one
 
consolidated
 
administration
 
flow.
 
These
 
changes
 
make
 
the
 
normal
 
and
 
negative
 
journeys
 
easier
 
to
 
review
 
across
 
the
 
five
 
component
 
areas.
 
This
 
remains
 
prototype
 
evidence;
 
no
 
usability
 
study
 
or
 
accessibility
 
test
 
has
 
been
 
completed.
 
Frontend  work  remains  on  exporting  and  checking  all  current  Figma  frames,  verifying  
the
 
six
 
flow
 
links,
 
keyboard
 
operation,
 
role
 
restrictions
 
and
 
readable
 
contrast.
 
Interface
 
terms
 
also
 
need
 
to
 
match
 
the
 
models.
 
A
 
reservation
 
before
 
payment
 
must
 
remain
 
distinguishable
 
from
 
final
 
stock
 
reduction,
 
and
 
a
 
repeated
 
payment
 
request
 
22  

## Page 33

must  display  the  stored  result  or  a  conflict  rather  than  appear  to  execute  again.  The  
resulting
 
React
 
views
 
must
 
obtain
 
these
 
states
 
from
 
the
 
responsible
 
services.
 
6.6  Summary  
The  interface  evidence  comprises  eleven  earlier  HTML  and  Google  Stitch  screens  
with
 
local
 
simulations
 
and
 
a
 
newer
 
Figma
 
design
 
documented
 
as
 
fifteen
 
active
 
core
 
screens
 
across
 
six
 
module-oriented
 
flows.
 
Together
 
they
 
show
 
how
 
the
 
proposed
 
journey
 
and
 
component
 
boundaries
 
may
 
be
 
presented.
 
They
 
do
 
not
 
establish
 
backend
 
processing,
 
persistence
 
or
 
integration.
 
Chapter
 
7
 
discusses
 
progress
 
and
 
the
 
evaluation
 
needed
 
once
 
the
 
services
 
are
 
runnable.
 
23  

## Page 34

Chapter  7  
Discussion
 
and
 
Remaining
 
Work
 
7.1  Introduction  
The  requirements,  UML  models  and  interface  prototypes  describe  how  AgentPay  
Nexus
 
is
 
intended
 
to
 
work.
 
The
 
payment
 
and
 
approval
 
controls
 
still
 
need
 
to
 
be
 
implemented
 
and
 
demonstrated
 
together.
 
This
 
chapter
 
reviews
 
progress
 
against
 
the
 
objectives,
 
unresolved
 
design
 
issues,
 
and
 
the
 
development
 
and
 
evaluation
 
work
 
that
 
remains.
 
7.2  Progress  against  the  objectives  
The  proposal,  protocol  review,  requirements  and  component  models  provide  evidence  
of
 
work
 
toward
 
O1
 
and
 
O2.
 
Eleven
 
earlier
 
HTML
 
and
 
Google
 
Stitch
 
screens
 
and
 
the
 
newer
 
fifteen-screen
 
Figma
 
design
 
explain
 
the
 
shopper
 
journey
 
and
 
six
 
module-oriented
 
flows.
 
O3
 
is
 
currently
 
represented
 
by
 
design
 
and
 
interface
 
prototyping;
 
persistent
 
backend
 
behavior
 
and
 
integrated
 
services
 
have
 
not
 
been
 
demonstrated.
 
O4
 
has
 
an
 
evaluation
 
plan
 
rather
 
than
 
measured
 
results.
 
Report
 
preparation
 
and
 
contribution
 
documentation
 
continue
 
under
 
O5.
 
Table  7.1  separates  the  artefacts  currently  available  from  the  evidence  still  needed.  It  
treats
 
the
 
earlier
 
HTML
 
and
 
Google
 
Stitch
 
screens
 
and
 
the
 
current
 
Figma
 
design
 
as
 
interface
 
evidence,
 
not
 
implementation
 
evidence.
 
This
 
distinction
 
matters
 
because
 
a
 
displayed
 
receipt,
 
verification
 
status
 
or
 
latency
 
value
 
can
 
look
 
like
 
an
 
execution
 
result
 
even
 
when
 
it
 
is
 
only
 
sample
 
content.
 
Table  7.1:  Current  project  status  and  remaining  evidence  
Work  area  Current  position  Remaining  evidence  
Requirements  and  design  
Proposal  requirements  and  corrected  local  UML  available.  
Confirm  conceptual  schema  decisions.  
User  interface  
Eleven  earlier  HTML  and  Google  Stitch  screens  plus  a  current  Figma  design  with  six  module  flows  and  fifteen  active  core  screens.  
Fresh  current  Figma  exports,  verified  prototype  links,  connected  React  views,  accessibility  checks  and  user  feedback.  
24  

## Page 35

Work  area  Current  position  Remaining  evidence  
Backend  and  data  
Service  and  data  responsibilities  designed.  
Runnable  APIs,  migrations  and  persistent  state.  
Integration  
Journey  and  failure  contracts  modeled.  
Working  approved  purchase,  rejection  and  retry  scenarios.  
Evaluation  
Acceptance  targets  and  scenarios  specified.  
Recorded  test  outputs,  performance  measurements  and  recovery  timing.  
Deployment  
Choreo  target  and  Compose  fallback  selected.  
Reproducible  builds,  deployed  services  and  health  checks.  
7.3  Design  findings  and  limitations  
The  design  review  identified  several  boundaries  that  implementation  must  preserve.  
Merchant-signed
 
checkout
 
evidence
 
must
 
remain
 
separate
 
from
 
approved
 
payment
 
authority.
 
The
 
Bank
 
must
 
distinguish
 
new
 
requests,
 
matching
 
replays
 
and
 
conflicting
 
reuse.
 
Audit
 
must
 
validate
 
submitted
 
events
 
before
 
persistence.
 
The
 
corrected
 
UML
 
distinguishes
 
the
 
Merchant-signed
 
Checkout
 
JWT
 
from
 
the
 
user-authorized
 
CheckoutMandate.
 
It
 
assigns
 
mandate-content
 
preparation
 
to
 
the
 
Shopping
 
Agent,
 
user
 
review
 
and
 
signature
 
acquisition
 
to
 
the
 
Wallet
 
Trusted
 
Surface,
 
and
 
CheckoutMandate
 
verification
 
to
 
the
 
Merchant
 
[6].
 
The
 
local
 
user
 
credential
 
or
 
protected
 
Agent
 
Provider
 
key
 
remains
 
unresolved
 
and
 
requires
 
team
 
or
 
WSO2
 
confirmation;
 
full
 
AP2
 
conformance
 
is
 
therefore
 
not
 
claimed.
 
Interface
 
wording
 
must
 
reflect
 
these
 
distinctions.
 
The  UML  and  Figma  prototypes  describe  intended  behavior  and  do  not  prove  runtime  
security
 
or
 
completed
 
integration.
 
Physical
 
schema
 
choices,
 
signing
 
roles
 
and
 
versioned
 
payloads
 
need
 
further
 
agreement
 
and
 
implementation
 
review.
 
Local
 
copies
 
cannot
 
establish
 
consistency
 
with
 
online
 
revisions
 
that
 
were
 
not
 
inspected.
 
Performance,
 
security,
 
accessibility
 
and
 
usability
 
have
 
not
 
yet
 
been
 
measured,
 
so
 
no
 
achieved
 
result
 
is
 
claimed
 
for
 
these
 
areas.
 
7.4  Planned  evaluation  
Evaluation  will  begin  with  deterministic  unit  and  contract  tests,  followed  by  complete  
purchase
 
journeys
 
across
 
the
 
services.
 
For
 
an
 
approved
 
purchase,
 
the
 
evidence
 
must
 
show
 
approval
 
of
 
the
 
exact
 
checkout
 
terms,
 
one
 
payment
 
execution
 
and
 
one
 
25  

## Page 36

completed  order.  Negative  cases  will  cover  altered  or  expired  evidence,  invalid  
signatures,
 
unauthorized
 
access,
 
insufficient
 
funds,
 
key
 
conflicts
 
and
 
repeated
 
result
 
delivery.
 
Appendix
 
E
 
lists
 
the
 
initial
 
scenarios
 
and
 
the
 
records
 
each
 
test
 
execution
 
should
 
retain.
 
The  proposal  sets  three  measurable  targets:  at  least  95%  of  non-language-model  API  
requests
 
within
 
two
 
seconds
 
at
 
25
 
concurrent
 
demo
 
users,
 
at
 
least
 
75%
 
statement
 
coverage
 
for
 
critical
 
backend
 
logic,
 
and
 
fallback
 
restoration
 
within
 
ten
 
minutes.
 
These
 
are
 
acceptance
 
targets,
 
not
 
results.
 
Usability
 
checks
 
will
 
cover
 
understanding
 
the
 
purchase
 
terms,
 
visible
 
consent,
 
keyboard
 
operation
 
and
 
clear
 
errors.
 
All
 
measurements
 
must
 
identify
 
the
 
environment
 
and
 
distinguish
 
model-response
 
latency
 
from
 
deterministic
 
API
 
latency.
 
7.5  Remaining  development  plan  
The  immediate  development  task  is  to  agree  component  contracts,  translate  the  
current
 
Figma
 
application
 
shell
 
into
 
shared
 
React
 
components,
 
and
 
implement
 
a
 
minimal
 
approved-purchase
 
path
 
with
 
shared
 
mock
 
data.
 
Later
 
iterations
 
will
 
add
 
rejection,
 
replay
 
and
 
key-conflict
 
cases,
 
correlated
 
audit
 
events
 
and
 
authorized
 
scenario
 
reset.
 
All
 
fifteen
 
active
 
screen
 
states
 
then
 
need
 
authoritative
 
service
 
responses,
 
automated
 
regression
 
checks
 
and
 
a
 
reproducible
 
deployment.
 
Fresh
 
Figma
 
exports
 
and
 
a
 
verified
 
six-flow
 
click-through
 
are
 
also
 
needed
 
for
 
the
 
final
 
UI
 
record.
 
The  proposal  places  code  review  in  December  2026  and  final-report  activities  in  
February
 
and
 
March
 
2027.
 
These
 
dates
 
remain
 
a
 
planning
 
baseline
 
until
 
checked
 
against
 
current
 
Faculty
 
notices.
 
Appendix
 
E
 
records
 
the
 
intended
 
work.
 
A
 
milestone
 
is
 
not
 
treated
 
as
 
completed
 
simply
 
because
 
its
 
proposed
 
date
 
has
 
passed.
 
7.6  Summary  
At  the  interim  stage,  AgentPay  Nexus  has  a  requirements  and  design  baseline  
supported
 
by
 
eleven
 
earlier
 
HTML
 
and
 
Google
 
Stitch
 
screens
 
and
 
a
 
newer
 
Figma
 
design
 
with
 
fifteen
 
active
 
core
 
screens
 
in
 
six
 
module-oriented
 
flows.
 
The
 
next
 
stage
 
must
 
implement
 
and
 
integrate
 
the
 
services,
 
then
 
evaluate
 
them
 
with
 
reproducible
 
evidence.
 
Explicit
 
consent,
 
safe
 
rejection
 
and
 
one-time
 
processing
 
remain
 
the
 
main
 
behaviors
 
that
 
the
 
working
 
application
 
must
 
demonstrate.
 
26  

## Page 37

References  
[1]  A2A  Protocol  Working  Group.  Agent2Agent  Protocol  Specification.  
https://a2a-protocol.org/latest/specification/.
 
Accessed
 
19
 
October
 
2026.
 [2]  AgentOps  Group  30.  AgentPay  Nexus  Final  Project  Proposal.  Level  2,  Faculty  of  
Information
 
Technology,
 
University
 
of
 
Moratuwa,
 
2026.
 
Internal
 
project
 
document.
 [3]  Agile  Manifesto  Authors.  Principles  behind  the  Agile  Manifesto.  
https://agilemanifesto.org/principles.html.
 
Accessed
 
19
 
October
 
2026.
 [4]  Docker.  Docker  Compose  Documentation.  https://docs.docker.com/compose/.  
Accessed
 
19
 
October
 
2026.
 [5]  FastAPI.  Features.  https://fastapi.tiangolo.com/features/.  Accessed  19  October  
2026.
 [6]  Google  Agentic  Commerce.  Agentic  Payment  Protocol  Specification,  version  
0.2.0,
 
and
 
AP2
 
repository.
 
https://github.com/google-agentic-commerce/AP2/blob/v0.2.0/docs/ap2/specification.
md.
 
Repository:
 
https://github.com/google-agentic-commerce/AP2.
 
Accessed
 
19
 
October
 
2026.
 [7]  Microsoft.  The  TypeScript  Handbook.  
https://www.typescriptlang.org/docs/handbook/intro.html.
 
Accessed
 
19
 
October
 
2026.
 [8]  Model  Context  Protocol.  Specification.  
https://modelcontextprotocol.io/specification/.
 
Accessed
 
19
 
October
 
2026.
 
27  

## Page 38

[9]  OpenAI.  Buy  it  in  ChatGPT  Instant  Checkout  and  the  Agentic  Commerce  
Protocol,
 
29
 
September
 
2025.
 
https://openai.com/index/buy-it-in-chatgpt/.
 
Accessed
 
19
 
October
 
2026.
 [10]  PostgreSQL  Global  Development  Group.  PostgreSQL  Documentation  
Transaction
 
Isolation.
 
https://www.postgresql.org/docs/current/transaction-iso.html.
 
Accessed
 
19
 
October
 
2026.
 [11]  Pydantic.  Why  use  Pydantic  Validation.  
https://pydantic.dev/docs/validation/latest/get-started/why/.
 
Accessed
 
19
 
October
 
2026.
 [12]  React.  Quick  Start.  https://react.dev/learn.  Accessed  19  October  2026.  [13]  WSO2.  Choreo  Product  Brief.  https://wso2.com/files/Choreo-Product-Brief.pdf.  
Accessed
 
19
 
October
 
2026.
 [14]  x402  Foundation.  x402  Protocol  Specification  version  2.  
https://github.com/x402-foundation/x402/blob/main/specs/x402-specification-v2.md.
 
Accessed
 
19
 
October
 
2026.
 
28  

## Page 39

Appendix  A  
Individual's
 
Contribution
 
to
 
the
 
Project
 
Jayalath  J.H.P.H.K.  [REDACTED:student-id]  
My  assigned  component  is  the  Conversational  Shopping  Agent.  The  proposal  gives  
this
 
role
 
responsibility
 
for
 
the
 
chat
 
and
 
progress
 
interface,
 
intent
 
and
 
session
 
records,
 
orchestration,
 
streaming,
 
and
 
integration
 
with
 
Merchant,
 
Wallet
 
and
 
Audit.
 
It
 
begins
 
the
 
purchase
 
journey
 
by
 
recording
 
what
 
the
 
shopper
 
wants.
 
Approval
 
of
 
exact
 
payment
 
terms
 
remains
 
a
 
Wallet
 
responsibility.
 
The  component  design  covers  request  capture,  product  discovery  and  the  handoff  of  
selected
 
checkout
 
evidence
 
to
 
the
 
Wallet.
 
Its
 
five
 
diagram
 
types
 
describe
 
the
 
user
 
interactions,
 
data
 
concepts,
 
process
 
flow,
 
messages
 
and
 
proposed
 
classes.
 
The
 
interface
 
material
 
includes
 
the
 
Shopper
 
workspace
 
and
 
the
 
shopping
 
activity
 
and
 
intent
 
guardrails
 
screen,
 
which
 
illustrate
 
budget
 
constraints,
 
candidate
 
selection
 
and
 
progress
 
states.
 
The  component  design  distinguishes  a  purchase  preference  from  approval  of  an  exact  
payment.
 
The
 
Agent
 
hands
 
the
 
checkout
 
to
 
the
 
Wallet
 
instead
 
of
 
carrying
 
out
 
trusted
 
approval
 
itself.
 
This
 
also
 
affects
 
progress
 
reporting:
 
selecting
 
a
 
product
 
or
 
recommending
 
an
 
offer
 
must
 
not
 
be
 
displayed
 
as
 
a
 
completed
 
order.
 
The
 
models
 
keep
 
conversational
 
interpretation
 
separate
 
from
 
the
 
deterministic
 
checks
 
performed
 
by
 
the
 
other
 
services.
 
My  remaining  responsibilities  are  to  implement  the  selected  frontend  components,  
persist
 
intent
 
and
 
session
 
data,
 
connect
 
Merchant
 
discovery
 
and
 
Wallet
 
handoff,
 
and
 
emit
 
traceable
 
events.
 
Planned
 
tests
 
cover
 
request
 
capture,
 
retained
 
constraints,
 
rejected
 
handoffs
 
and
 
consistent
 
progress
 
updates.
 
These
 
backend
 
integrations
 
and
 
tests
 
have
 
not
 
yet
 
been
 
demonstrated.
 
Shared  responsibilities  include  requirements,  reviews,  integration,  testing,  
deployment,
 
documentation
 
and
 
presentations.
 
The
 
proposal
 
allocates
 
each
 
member
 
an
 
equal
 
share
 
of
 
team
 
effort;
 
this
 
allocation
 
is
 
a
 
plan
 
rather
 
than
 
a
 
measured
 
contribution
 
percentage
 
[2].
 
29  

## Page 40

Appendix  A  continued  
Dahamsa  WKMS  [REDACTED:student-id]  
My  assigned  component  is  Merchant  and  Cart.  The  proposal  allocates  catalogue,  cart  
and
 
administration
 
interfaces;
 
search,
 
pricing,
 
inventory
 
and
 
checkout
 
APIs;
 
and
 
order
 
and
 
payment-result
 
validation
 
to
 
this
 
role.
 
Merchant
 
owns
 
the
 
purchase
 
terms
 
and
 
order
 
state.
 
Wallet
 
owns
 
the
 
approval
 
decision,
 
and
 
Bank
 
owns
 
the
 
simulated
 
balance
 
and
 
payment
 
execution.
 
The  Merchant  design  covers  discovery,  cart  selection,  price  and  stock  validation,  
checkout
 
creation,
 
and
 
order
 
completion
 
after
 
a
 
validated
 
successful
 
payment.
 
Its
 
interface
 
prototypes
 
include
 
the
 
storefront
 
and
 
active
 
cart,
 
alongside
 
inventory
 
and
 
order
 
administration.
 
These
 
screens
 
illustrate
 
current
 
prices,
 
reserved
 
stock,
 
checkout
 
expiry,
 
a
 
completed
 
order
 
and
 
a
 
controlled
 
changed-price
 
scenario.
 
The  design  needs  to  keep  a  merchant  offer  distinguishable  from  an  approved  
purchase.
 
Merchant-signed
 
checkout
 
evidence
 
cannot
 
stand
 
in
 
for
 
consent,
 
and
 
changed
 
terms
 
require
 
another
 
review.
 
Repeated
 
result
 
delivery
 
presents
 
a
 
separate
 
risk.
 
After
 
a
 
valid
 
success
 
has
 
completed
 
an
 
order,
 
Merchant
 
must
 
return
 
that
 
existing
 
completion
 
without
 
another
 
inventory
 
reduction.
 
Temporary
 
reservation
 
and
 
final
 
stock
 
change
 
therefore
 
have
 
different
 
meanings
 
in
 
the
 
models.
 
My  remaining  responsibilities  are  catalogue  and  checkout  persistence,  exact-term  
revalidation,
 
atomic
 
order
 
completion
 
and
 
integration
 
with
 
Wallet
 
and
 
Bank
 
results.
 
Planned
 
tests
 
cover
 
changed
 
price
 
or
 
stock,
 
expiry,
 
invalid
 
checkout
 
binding
 
and
 
repeated
 
successful
 
results.
 
The
 
database
 
design
 
remains
 
conceptual
 
and
 
needs
 
agreement
 
before
 
migrations
 
are
 
written.
 
Shared  responsibilities  include  requirements,  reviews,  integration,  testing,  
deployment,
 
documentation
 
and
 
presentations.
 
The
 
proposal
 
allocates
 
each
 
member
 
an
 
equal
 
share
 
of
 
team
 
effort;
 
this
 
allocation
 
is
 
a
 
plan
 
rather
 
than
 
a
 
measured
 
contribution
 
percentage
 
[2].
 
30  

## Page 41

Appendix  A  continued  
Seneviratne  MVTP  [REDACTED:student-id]  
My  assigned  component  is  Secure  Wallet  and  AP2  Mandates.  The  proposal  allocates  
the
 
approval
 
interface
 
and
 
records,
 
mandate
 
creation,
 
signing,
 
verification,
 
access
 
control,
 
and
 
integration
 
with
 
Merchant
 
and
 
Bank
 
to
 
this
 
role.
 
The
 
Wallet
 
is
 
the
 
trusted
 
surface
 
where
 
the
 
shopper
 
sees
 
the
 
exact
 
purchase
 
terms
 
and
 
explicitly
 
accepts
 
or
 
rejects
 
them.
 
The  design  includes  five  component  diagrams  and  two  interface  views:  trusted  
purchase
 
review
 
and
 
the
 
mandate
 
vault
 
and
 
verifier.
 
The
 
review
 
screen
 
displays
 
item,
 
merchant,
 
amount,
 
expiry
 
and
 
mock
 
credential
 
options.
 
The
 
evidence
 
screen
 
illustrates
 
linked
 
checkout
 
and
 
payment
 
information,
 
verification
 
indicators
 
and
 
a
 
tampered-checkout
 
simulation.
 
These
 
views
 
are
 
prototypes
 
and
 
do
 
not
 
demonstrate
 
an
 
implemented
 
cryptographic
 
service.
 
The  Wallet  design  needs  to  preserve  the  same  terms  from  review  to  payment  
evidence.
 
Merchant
 
evidence
 
is
 
checked
 
before
 
review,
 
and
 
approval
 
cannot
 
be
 
reused
 
after
 
those
 
terms
 
change.
 
The
 
conceptual
 
schema
 
also
 
displays
 
MANDATE
 
as
 
a
 
shared
 
parent
 
so
 
that
 
signatures
 
and
 
checkout/payment
 
subtypes
 
have
 
meaningful
 
references.
 
The
 
relationships
 
describe
 
the
 
intended
 
authority
 
chain;
 
the
 
precise
 
signing-role
 
allocation
 
still
 
requires
 
agreement
 
with
 
the
 
pinned
 
protocol.
 
My  remaining  responsibilities  are  role  checks,  approval  records,  versioned  evidence  
formats,
 
signing,
 
verification
 
and
 
Bank
 
integration.
 
Planned
 
checks
 
reject
 
altered
 
or
 
expired
 
evidence,
 
mismatched
 
checkout
 
terms
 
and
 
unauthorized
 
actions.
 
Private
 
keys,
 
credentials
 
and
 
complete
 
tokens
 
must
 
remain
 
outside
 
audit
 
output.
 
Physical
 
schema
 
choices
 
and
 
protocol-role
 
details
 
are
 
not
 
yet
 
confirmed
 
implementation
 
decisions.
 
Shared  responsibilities  include  requirements,  reviews,  integration,  testing,  
deployment,
 
documentation
 
and
 
presentations.
 
The
 
proposal
 
allocates
 
each
 
member
 
an
 
equal
 
share
 
of
 
team
 
effort;
 
this
 
allocation
 
is
 
a
 
plan
 
rather
 
than
 
a
 
measured
 
contribution
 
percentage
 
[2].
 
31  

## Page 42

Appendix  A  continued  
Udeshika  P  S  [REDACTED:student-id]  
My  assigned  component  is  Audit,  Transaction  and  Monitoring.  The  proposal  allocates  
the
 
dashboard,
 
event
 
collection,
 
correlation,
 
search,
 
reporting,
 
append-only
 
records
 
and
 
integration
 
with
 
every
 
component
 
to
 
this
 
role.
 
The
 
service
 
is
 
intended
 
to
 
explain
 
successful
 
purchases
 
and
 
rejected
 
attempts
 
through
 
related
 
events
 
and
 
component
 
status
 
information.
 
The  design  includes  five  component  diagrams,  an  end-to-end  trace  timeline  interface  
and
 
a
 
health
 
and
 
failure-rejection
 
interface.
 
A
 
shared
 
demonstration-controls
 
screen
 
is
 
also
 
present
 
in
 
the
 
UI
 
set.
 
Its
 
position
 
in
 
Audit
 
navigation
 
does
 
not
 
make
 
Audit
 
the
 
owner
 
of
 
all
 
reset
 
actions.
 
Authorized
 
administrative
 
operations
 
must
 
still
 
respect
 
the
 
state
 
and
 
access
 
rules
 
of
 
the
 
services
 
they
 
affect.
 
The  design  separates  event  submission  from  storage.  Source  services  submit  events,  
and
 
Audit
 
checks
 
the
 
required
 
information
 
before
 
appending
 
valid
 
records.
 
AuditEvent
 
includes
 
an
 
outcome
 
attribute
 
so
 
that
 
a
 
timeline
 
can
 
explain
 
success
 
and
 
rejection.
 
Correlation
 
also
 
needs
 
consistent
 
identifiers
 
and
 
redacted
 
details;
 
collecting
 
events
 
must
 
not
 
expose
 
credentials
 
or
 
complete
 
tokens.
 
My  remaining  responsibilities  are  event  ingestion  and  validation,  append-only  
persistence,
 
trace
 
search,
 
timeline
 
display
 
and
 
health
 
integration.
 
Planned
 
tests
 
cover
 
missing
 
fields,
 
visible
 
outcomes,
 
cross-component
 
correlation
 
and
 
rejected
 
ingestion.
 
Persistent
 
records,
 
measured
 
service
 
health
 
and
 
an
 
operational
 
dashboard
 
remain
 
implementation
 
work;
 
sample
 
screens
 
do
 
not
 
establish
 
that
 
they
 
already
 
exist.
 
Shared  responsibilities  include  requirements,  reviews,  integration,  testing,  
deployment,
 
documentation
 
and
 
presentations.
 
The
 
proposal
 
allocates
 
each
 
member
 
an
 
equal
 
share
 
of
 
team
 
effort;
 
this
 
allocation
 
is
 
a
 
plan
 
rather
 
than
 
a
 
measured
 
contribution
 
percentage
 
[2].
 
32  

## Page 43

Appendix  A  continued  
Kamburawala  K.K.D.S.V.  [REDACTED:student-id]  
My  assigned  component  is  Mock  Bank  and  Payment.  The  proposal  allocates  account  
and
 
payment
 
interfaces,
 
balance
 
and
 
limit
 
checks,
 
authorization,
 
idempotency,
 
ledger
 
records,
 
receipts,
 
and
 
Wallet
 
and
 
Merchant
 
integration.
 
Bank
 
owns
 
simulated
 
payment
 
execution
 
and
 
must
 
retain
 
an
 
authoritative
 
outcome
 
without
 
executing
 
an
 
accepted
 
request
 
twice.
 
The  design  includes  five  component  diagrams  and  two  interface  views:  account  
overview
 
with
 
digital
 
receipts,
 
and
 
authorization
 
with
 
ledger
 
and
 
replay
 
information.
 
These
 
screens
 
illustrate
 
account
 
checks,
 
payment
 
decisions
 
and
 
duplicate-request
 
handling
 
using
 
sample
 
data.
 
The
 
existing
 
Activity
 
and
 
Sequence
 
designs
 
also
 
show
 
rejection,
 
decline,
 
prior-result
 
return
 
and
 
auditing.
 
Repeated  requests  need  different  outcomes  depending  on  their  content.  A  matching  
key
 
and
 
request
 
returns
 
its
 
stored
 
outcome.
 
The
 
same
 
key
 
with
 
conflicting
 
data
 
is
 
rejected,
 
while
 
a
 
new
 
key
 
proceeds
 
to
 
authorization
 
checks.
 
The
 
corrected
 
Use
 
Case
 
model
 
separates
 
these
 
conditions.
 
Approved
 
execution
 
records
 
one
 
debit
 
and
 
ledger
 
entry;
 
Merchant
 
independently
 
prevents
 
another
 
order
 
completion
 
when
 
a
 
result
 
is
 
delivered
 
again.
 
My  remaining  responsibilities  are  atomic  key  claiming,  evidence  and  account  checks,  
decision
 
persistence,
 
receipts
 
and
 
result
 
delivery.
 
Planned
 
tests
 
must
 
show
 
that
 
a
 
retry
 
cannot
 
add
 
another
 
ledger
 
entry,
 
conflicting
 
reuse
 
is
 
rejected,
 
and
 
unsuccessful
 
outcomes
 
are
 
both
 
returned
 
and
 
audited.
 
The
 
current
 
models
 
describe
 
this
 
behavior,
 
but
 
runtime
 
handling
 
of
 
concurrent
 
requests
 
has
 
not
 
yet
 
been
 
demonstrated.
 
Shared  responsibilities  include  requirements,  reviews,  integration,  testing,  
deployment,
 
documentation
 
and
 
presentations.
 
The
 
proposal
 
allocates
 
each
 
member
 
an
 
equal
 
share
 
of
 
team
 
effort;
 
this
 
allocation
 
is
 
a
 
plan
 
rather
 
than
 
a
 
measured
 
contribution
 
percentage
 
[2].
 
33  

## Page 44

Appendix  B  
Software
 
Requirements
 
and
 
User
 
Stories
 
B.1  Purpose  and  scope  
This  specification  organizes  the  final  proposal  baseline  [2].  Chapters  1  and  4  describe  
its
 
users,
 
scope
 
and
 
five-component
 
approach.
 
All
 
assets
 
and
 
payments
 
are
 
simulated.
 
The
 
requirement
 
identifiers
 
keep
 
their
 
proposal
 
meanings,
 
while
 
the
 
acceptance
 
conditions
 
below
 
translate
 
them
 
into
 
criteria
 
for
 
later
 
evaluation.
 
They
 
are
 
not
 
records
 
of
 
passed
 
tests.
 
B.2  Functional  requirements  
Table  B.1  lists  all  functional  requirements  and  their  principal  ownership.  
Cross-component
 
requirements
 
retain
 
shared
 
responsibility
 
rather
 
than
 
assigning
 
all
 
behavior
 
to
 
one
 
service.
 
Table  B.1:  Functional  requirement  baseline  
ID  and  requirement  
Required  behavior  
Principal  owner  
FR-01  Mock  identity  and  role  access  
The  system  shall  provide  mock  user,  merchant,  wallet,  bank  and  administrator  identities  with  role-appropriate  access.  
All  
FR-02  Conversational  request  capture  
The  Shopping  Agent  shall  accept  a  natural-language  shopping  request  and  store  the  original  intent  and  constraints.  
Agent  
FR-03  Agent  response  streaming  
The  Shopping  Agent  shall  stream  responses  and  display  request,  checkout  and  payment  progress.  
Agent  
FR-04  Product  discovery  
The  Merchant  service  shall  search  the  catalogue  and  return  matching  products  with  merchant,  price  and  availability  data.  
Merchant  
FR-05  Price  and  inventory  validation  
The  Merchant  service  shall  validate  current  price  and  available  inventory  before  creating  or  approving  checkout.  
Merchant  
34  

## Page 45

ID  and  requirement  
Required  behavior  
Principal  owner  
FR-06  Cart  and  checkout  creation  
The  Merchant  service  shall  create  a  checkout  containing  item,  quantity,  price,  merchant,  total,  expiry  and  status.  
Merchant  
FR-07  Trusted  purchase  review  
The  Wallet  shall  display  the  exact  checkout,  payment  amount,  merchant,  expiry  and  constraints  before  requesting  approval.  
Wallet  
FR-08  Checkout  evidence  
The  system  shall  bind  the  approved  merchant  checkout  to  a  verifiable  Checkout  Mandate  or  equivalent  AP2  checkout  evidence.  
Merchant  /  Wallet  
FR-09  Payment  mandate  
The  Wallet  shall  create  and  sign  payment  evidence  bound  to  the  approved  checkout  and  selected  mock  credential.  
Wallet  
FR-10  Mandate  verification  
Receiving  components  shall  verify  schema  version,  signature,  expiry,  checkout  binding,  participant  identity  and  applicable  constraints.  
Receivers  
FR-11  Payment  execution  
The  Mock  Bank  shall  check  mock  account  status,  balance,  limits  and  duplicate  identifiers  before  authorizing  or  declining  payment.  
Bank  
FR-12  Ledger  and  receipts  
The  Mock  Bank  shall  record  the  decision  and  ledger  entry  and  return  a  receipt  or  structured  rejection  result.  
Bank  
FR-13  Order  completion  
The  Merchant  shall  update  order  and  inventory  state  only  after  receiving  a  valid  payment  result.  
Merchant  
FR-14  Audit  event  collection  
Every  component  shall  emit  structured  events  containing  trace,  transaction,  actor,  action,  timestamp  and  outcome  data.  
All  /  Audit  
FR-15  Audit  and  monitoring  dashboard  
The  Audit  service  shall  provide  searchable  transaction  timelines,  verification  results,  errors  and  component  health  information.  
Audit  
35  

## Page 46

ID  and  requirement  
Required  behavior  
Principal  owner  
FR-16  Failure-safe  rejection  
The  system  shall  reject  expired  evidence,  altered  checkout  data,  invalid  signatures,  insufficient  funds,  duplicate  execution  and  unauthorized  access.  
All  
FR-17  Administrative  demo  controls  
Authorized  team  members  shall  be  able  to  reset  mock  data,  inspect  service  status  and  prepare  reproducible  demonstration  scenarios.  
Shared  administration  
B.3  Non  functional  requirements  
Table  B.2  retains  all  quality  requirements  and  measurable  thresholds  from  the  
proposal.
 
These
 
define
 
acceptance
 
expectations
 
for
 
the
 
completed
 
system;
 
no
 
measurement
 
is
 
implied
 
by
 
listing
 
them
 
here.
 
Table  B.2:  Non  functional  requirement  baseline  
ID  and  quality  Required  behavior  or  target  
NFR-01  Security  
All  deployed  communication  shall  use  TLS;  secrets  shall  not  be  stored  in  source  control;  authorization  shall  follow  least  privilege.  
NFR-02  Deterministic  controls  
Price,  inventory,  mandate,  signature,  expiry,  balance  and  payment-state  decisions  shall  be  executed  by  deterministic  application  code,  not  solely  by  an  LLM.  
NFR-03  Auditability  
Every  critical  state  transition  shall  produce  an  immutable  or  append-only  audit  event  linked  by  trace  and  transaction  identifiers.  
NFR-04  Performance  
At  25  concurrent  demo  users,  at  least  95%  of  non-LLM  API  requests  should  complete  within  2  seconds  in  the  test  environment.  
NFR-05  Reliability  and  idempotency  
A  repeated  payment  request  with  the  same  idempotency  key  shall  not  create  a  second  ledger  entry  or  duplicate  order  completion.  
NFR-06  Data  integrity  
Database  transactions  and  constraints  shall  prevent  negative  balances,  invalid  state  transitions  and  inventory  reduction  without  confirmed  payment.  
36  

## Page 47

ID  and  quality  Required  behavior  or  target  
NFR-07  Recoverability  
Choreo  shall  provide  health-checked  managed  deployment;  the  documented  Docker  Compose  fallback  shall  restore  the  complete  demo  environment  within  10  minutes.  
NFR-08  Usability  and  accessibility  
The  human-present  flow  shall  clearly  show  item,  merchant,  price,  expiry,  constraints  and  decision  status,  with  keyboard-accessible  controls  and  readable  errors.  
NFR-09  Maintainability  
Components  shall  use  documented  interfaces,  modular  code,  code  review  and  automated  tests.  Critical  backend  logic  should  target  at  least  75%  statement  coverage.  
NFR-10  Portability  
The  application  shall  deploy  on  WSO2  Choreo  and  run  locally  through  Docker  Compose  on  supported  Windows  or  Linux  development  machines.  
NFR-11  Interoperability  
Inter-component  payloads  shall  follow  versioned  JSON  schemas  and  documented  REST,  A2A  or  MCP  interaction  patterns.  
NFR-12  Privacy  
Only  mock  data  shall  be  used;  components  shall  minimize  disclosures  and  shall  not  place  credentials,  private  keys  or  complete  tokens  in  logs.  
NFR-13  Observability  
Every  request  shall  carry  a  trace  ID,  and  the  system  shall  expose  structured  logs,  service  health  and  transaction  status  sufficient  to  diagnose  end-to-end  failures.  
B.4  User  stories  and  acceptance  conditions  
The  following  user  stories  express  the  functional  requirements  from  the  perspective  of  
the
 
participant
 
who
 
needs
 
each
 
behavior.
 
Their
 
acceptance
 
conditions
 
will
 
guide
 
demonstrations
 
and
 
automated
 
tests,
 
including
 
relevant
 
rejection
 
paths
 
as
 
well
 
as
 
successful
 
purchases.
 
US01  Mock  identity  and  role  access  
As  an  authorized  participant,  I  want  to  access  only  the  functions  allowed  for  my  mock  
role,
 
so
 
that
 
my
 
actions
 
remain
 
within
 
my
 
responsibilities.
 
Requirement:  FR-01.  Acceptance  condition:  A  permitted  role  can  access  its  functions  
and
 
a
 
disallowed
 
role
 
is
 
rejected
 
without
 
changing
 
protected
 
state.
 
37  

## Page 48

US02  Conversational  request  capture  
As  a  shopper,  I  want  to  record  my  purchase  request  and  constraints,  so  that  the  
selected
 
product
 
can
 
be
 
checked
 
against
 
my
 
intent.
 
Requirement:  FR-02.  Acceptance  condition:  The  stored  request  retains  the  original  
text
 
and
 
relevant
 
constraints
 
rather
 
than
 
relying
 
only
 
on
 
a
 
model-generated
 
summary.
 
US03  Agent  response  streaming  
As  a  shopper,  I  want  to  see  progress  during  discovery,  checkout,  approval  and  
payment,
 
so
 
that
 
I
 
know
 
whether
 
the
 
journey
 
is
 
waiting,
 
completed
 
or
 
rejected.
 
Requirement:  FR-03.  Acceptance  condition:  The  displayed  state  follows  authoritative  
component
 
outcomes
 
and
 
does
 
not
 
show
 
a
 
completed
 
purchase
 
while
 
payment
 
is
 
pending.
 
US04  Product  discovery  
As  a  shopper,  I  want  to  view  matching  catalogue  products,  so  that  I  can  choose  an  
available
 
offer.
 
Requirement:  FR-04.  Acceptance  condition:  Results  include  the  relevant  merchant,  
price
 
and
 
availability
 
and
 
remain
 
attributable
 
to
 
the
 
Merchant.
 
US05  Price  and  inventory  validation  
As  a  merchant,  I  want  to  recheck  price  and  stock  before  checkout  approval,  so  that  I  
do
 
not
 
accept
 
an
 
invalid
 
offer.
 
Requirement:  FR-05.  Acceptance  condition:  Changed  or  unavailable  terms  are  
rejected
 
or
 
returned
 
for
 
renewed
 
review
 
before
 
payment
 
authority
 
is
 
used.
 
US06  Cart  and  checkout  creation  
As  a  shopper,  I  want  to  receive  an  expiring  checkout  summary,  so  that  I  can  review  
the
 
exact
 
proposed
 
purchase.
 
Requirement:  FR-06.  Acceptance  condition:  The  checkout  contains  item,  quantity,  
price,
 
merchant,
 
total,
 
expiry
 
and
 
status.
 
38  

## Page 49

US07  Trusted  purchase  review  
As  a  wallet  user,  I  want  to  review  exact  purchase  terms  before  deciding,  so  that  
payment
 
follows
 
my
 
explicit
 
approval.
 
Requirement:  FR-07.  Acceptance  condition:  Approval  and  rejection  are  
distinguishable;
 
no
 
approval
 
is
 
inferred
 
from
 
conversation
 
or
 
navigation.
 
US08  Checkout  evidence  
As  a  shopper,  I  want  to  bind  my  approved  checkout  to  verifiable  evidence,  so  that  
later
 
processing
 
cannot
 
silently
 
substitute
 
terms.
 
Requirement:  FR-08.  Acceptance  condition:  An  approved  mandate  is  bound  to  the  
exact
 
approved
 
checkout
 
and
 
changed
 
terms
 
require
 
new
 
approval.
 
US09  Payment  mandate  
As  a  wallet  user,  I  want  to  create  payment  evidence  only  for  an  approved  checkout,  so  
that
 
the
 
selected
 
mock
 
credential
 
is
 
used
 
within
 
my
 
consent.
 
Requirement:  FR-09.  Acceptance  condition:  No  PaymentMandate  is  generated  for  
rejected,
 
invalid
 
or
 
changed
 
approved-checkout
 
evidence.
 
US10  Mandate  verification  
As  a  receiving  service,  I  want  to  verify  evidence  and  participant  constraints,  so  that  
invalid
 
authority
 
does
 
not
 
reach
 
execution.
 
Requirement:  FR-10.  Acceptance  condition:  Schema,  signature,  expiry,  binding,  
identity
 
and
 
applicable
 
constraints
 
are
 
checked
 
deterministically.
 
US11  Payment  execution  
As  a  bank  operator,  I  want  to  validate  account  status,  balance,  limits  and  duplicate  
identifiers,
 
so
 
that
 
a
 
request
 
is
 
processed
 
safely.
 
Requirement:  FR-11.  Acceptance  condition:  A  new  key  enters  account  checks;  a  
matching
 
replay
 
returns
 
its
 
stored
 
outcome;
 
conflicting
 
reuse
 
is
 
rejected
 
without
 
execution.
 
39  

## Page 50

US12  Ledger  and  receipts  
As  a  shopper,  I  want  to  receive  a  receipt  or  a  structured  rejection,  so  that  I  can  
understand
 
the
 
bank
 
decision.
 
Requirement:  FR-12.  Acceptance  condition:  An  approved  debit  has  one  ledger  entry  
and
 
decision;
 
a
 
decline
 
or
 
invalid
 
request
 
returns
 
a
 
structured
 
outcome
 
without
 
an
 
approved
 
debit.
 
US13  Order  completion  
As  a  merchant,  I  want  to  complete  an  order  only  after  validated  success,  so  that  
inventory
 
reflects
 
confirmed
 
payment.
 
Requirement:  FR-13.  Acceptance  condition:  Invalid,  declined  or  pending  results  do  
not
 
complete
 
an
 
order;
 
repeated
 
success
 
returns
 
the
 
existing
 
completion
 
without
 
another
 
stock
 
change.
 
US14  Audit  event  collection  
As  an  auditor,  I  want  to  collect  complete  events  from  every  component,  so  that  each  
transition
 
has
 
an
 
explainable
 
outcome.
 
Requirement:  FR-14.  Acceptance  condition:  Events  carry  trace,  transaction  where  
allocated,
 
actor,
 
action,
 
time
 
and
 
outcome;
 
invalid
 
events
 
are
 
rejected
 
rather
 
than
 
blindly
 
stored.
 
US15  Audit  and  monitoring  dashboard  
As  an  auditor,  I  want  to  search  correlated  traces  and  inspect  health,  so  that  I  can  
diagnose
 
a
 
journey
 
across
 
services.
 
Requirement:  FR-15.  Acceptance  condition:  A  known  trace  can  be  followed  across  
component
 
events
 
and
 
the
 
interface
 
distinguishes
 
observed
 
health
 
from
 
sample
 
data.
 
US16  Failure-safe  rejection  
As  a  shopper,  I  want  to  receive  safe  rejection  when  a  control  fails,  so  that  an  invalid  
attempt
 
does
 
not
 
move
 
funds
 
or
 
finalize
 
an
 
order.
 
Requirement:  FR-16.  Acceptance  condition:  Attempts  involving  expired  or  altered  
evidence,
 
unauthorized
 
access
 
or
 
duplicate
 
execution
 
are
 
rejected,
 
and
 
their
 
outcomes
 
are
 
returned
 
and
 
audited.
 
40  

## Page 51

US17  Administrative  demo  controls  
As  an  authorized  team  member,  I  want  to  reset  mock  data,  inspect  health  and  load  a  
known
 
scenario,
 
so
 
that
 
I
 
can
 
reproduce
 
the
 
demonstration.
 
Requirement:  FR-17.  Acceptance  condition:  The  authorized  role  can  prepare  
documented
 
sample
 
state;
 
unauthorized
 
users
 
cannot
 
trigger
 
reset
 
or
 
scenario
 
changes.
 
B.5  Interfaces  constraints  and  unresolved  design  details  
Chapters  4  and  5  define  component  inputs  and  outputs  at  responsibility  level.  
Endpoint
 
paths,
 
migrations,
 
protocol
 
versions,
 
signing
 
algorithms
 
and
 
persistent
 
constraints
 
still
 
need
 
agreement
 
before
 
integration.
 
Helper
 
operations
 
in
 
the
 
UML
 
describe
 
conceptual
 
contracts
 
rather
 
than
 
existing
 
APIs.
 
The
 
baseline
 
is
 
a
 
human-present
 
purchase
 
with
 
explicit
 
review;
 
it
 
includes
 
neither
 
a
 
real
 
bank
 
connection
 
nor
 
live
 
settlement.
 
41  

## Page 52

Appendix  C  
Individual
 
UML
 
and
 
ER
 
Diagrams
 
Figures  C.1  to  C.25  present  the  individual  draw.io  diagrams.  Each  member  has  five  
diagrams:
 
Use
 
Case,
 
Entity
 
Relationship,
 
Activity,
 
Sequence
 
and
 
Class.
 
Every
 
individual
 
diagram
 
appears
 
once
 
under
 
its
 
component.
 
Captions
 
and
 
descriptions
 
identify
 
the
 
figures.
 
The  editable  draw.io  files  are  retained  for  live  screen  sharing.  The  inserted  exports  
preserve
 
labels,
 
guards,
 
arrowheads
 
and
 
cardinalities.
 
Each
 
diagram
 
is
 
scaled
 
within
 
its
 
page
 
without
 
changing
 
its
 
UML
 
content
 
or
 
aspect
 
ratio.
 
42  

## Page 53

Conversational  Shopping  Agent  
Jayalath  J.H.P.H.K.  ([REDACTED:student-id]).  Figure  C.1  illustrates  request  capture,  discovery,  
mandate-content
 
preparation
 
and
 
the
 
Trusted
 
Surface
 
handoff;
 
trusted
 
approval
 
remains
 
with
 
Wallet.
 
Figure  C.1:  Conversational  Shopping  Agent  use  case  diagram  
43  


## Page 54

Conversational  Shopping  Agent  
Jayalath  J.H.P.H.K.  ([REDACTED:student-id]).  Figure  C.2  illustrates  sessions,  messages,  intent  and  
orchestration
 
records
 
as
 
conceptual
 
data.
 
Figure  C.2:  Conversational  Shopping  Agent  entity  relationship  diagram  
44  


## Page 55

Conversational  Shopping  Agent  
Jayalath  J.H.P.H.K.  ([REDACTED:student-id]).  Figure  C.3  illustrates  product  selection,  receipt  of  the  
Merchant-signed
 
Checkout
 
JWT,
 
mandate-content
 
preparation
 
and
 
Wallet
 
Trusted
 
Surface
 
review.
 
Figure  C.3:  Conversational  Shopping  Agent  activity  diagram  
45  


## Page 56

Conversational  Shopping  Agent  
Jayalath  J.H.P.H.K.  ([REDACTED:student-id]).  Figure  C.4  illustrates  the  Shopping  Agent  receiving  
the
 
Merchant-signed
 
Checkout
 
JWT,
 
preparing
 
both
 
mandate
 
contents
 
and
 
requesting
 
Wallet
 
Trusted
 
Surface
 
review.
 
Figure  C.4:  Conversational  Shopping  Agent  sequence  diagram  
46  


## Page 57

Conversational  Shopping  Agent  
Jayalath  J.H.P.H.K.  ([REDACTED:student-id]).  Figure  C.5  illustrates  proposed  Agent  classes  for  
intent,
 
orchestration
 
and
 
mandate-content
 
preparation.
 
Figure  C.5:  Conversational  Shopping  Agent  class  diagram  
47  


## Page 58

Merchant  and  Cart  
Dahamsa  WKMS  ([REDACTED:student-id]).  Figure  C.6  illustrates  catalogue,  cart  and  checkout  
responsibilities
 
with
 
Wallet
 
and
 
Mock
 
Bank
 
as
 
separate
 
actors.
 
Figure  C.6:  Merchant  and  Cart  use  case  diagram  
48  


## Page 59

Merchant  and  Cart  
Dahamsa  WKMS  ([REDACTED:student-id]).  Figure  C.7  illustrates  products,  checkout  and  order  
data,
 
with
 
conceptual
 
relationships
 
and
 
ownership.
 
Figure  C.7:  Merchant  and  Cart  entity  relationship  diagram  
49  


## Page 60

Merchant  and  Cart  
Dahamsa  WKMS  ([REDACTED:student-id]).  Figure  C.8  illustrates  Merchant  creation  of  the  signed  
Checkout
 
JWT,
 
verification
 
of
 
the
 
user-authorized
 
CheckoutMandate
 
and
 
valid-result
 
order
 
completion.
 
50  

## Page 61

Figure  C.8:  Merchant  and  Cart  activity  diagram  
51  


## Page 62

Merchant  and  Cart  
Dahamsa  WKMS  ([REDACTED:student-id]).  Figure  C.9  illustrates  the  Merchant-signed  Checkout  
JWT,
 
Merchant
 
verification
 
of
 
the
 
user-authorized
 
CheckoutMandate
 
and
 
payment-result
 
validation
 
before
 
one
 
order
 
completion.
 
52  

## Page 63

Figure  C.9:  Merchant  and  Cart  sequence  diagram  
53  


## Page 64

Merchant  and  Cart  
Dahamsa  WKMS  ([REDACTED:student-id]).  Figure  C.10  illustrates  proposed  Merchant  operations  
for
 
signing
 
the
 
Checkout
 
JWT,
 
verifying
 
the
 
CheckoutMandate
 
and
 
completing
 
an
 
order
 
after
 
a
 
valid
 
result.
 
Figure  C.10:  Merchant  and  Cart  class  diagram  
54  


## Page 65

Secure  Wallet  and  AP2  Mandates  
Seneviratne  MVTP  ([REDACTED:student-id]).  Figure  C.11  illustrates  Wallet  Trusted  Surface  review  
and
 
user-authorized
 
signatures
 
for
 
closed
 
mandate
 
contents
 
prepared
 
by
 
the
 
Shopping
 
Agent.
 
Figure  C.11:  Secure  Wallet  and  AP2  Mandates  use  case  diagram  
55  


## Page 66

Secure  Wallet  and  AP2  Mandates  
Seneviratne  MVTP  ([REDACTED:student-id]).  Figure  C.12  illustrates  the  shared  MANDATE  parent,  
checkout/payment
 
subtypes
 
and
 
signature
 
references.
 
Figure  C.12:  Secure  Wallet  and  AP2  Mandates  entity  relationship  diagram  
56  


## Page 67

Secure  Wallet  and  AP2  Mandates  
Seneviratne  MVTP  ([REDACTED:student-id]).  Figure  C.13  illustrates  Checkout  JWT  checks,  explicit  
review,
 
user-authorized
 
mandate
 
signatures
 
and
 
handoff
 
to
 
the
 
relevant
 
verifiers.
 
 
Figure  C.13:  Secure  Wallet  and  AP2  Mandates  activity  diagram  
57  


## Page 68

Secure  Wallet  and  AP2  Mandates  
Seneviratne  MVTP  ([REDACTED:student-id]).  Figure  C.14  illustrates  Trusted  Surface  approval,  
user-authorized
 
mandates,
 
Merchant
 
CheckoutMandate
 
verification
 
and
 
payment-side
 
verification.
 
 
Figure  C.14:  Secure  Wallet  and  AP2  Mandates  sequence  diagram  
58  


## Page 69

Secure  Wallet  and  AP2  Mandates  
Seneviratne  MVTP  ([REDACTED:student-id]).  Figure  C.15  illustrates  proposed  Wallet,  mandate  and  
approval
 
concepts
 
while
 
leaving
 
the
 
user
 
credential
 
or
 
protected
 
signing
 
key
 
unresolved.
 
 
Figure  C.15:  Secure  Wallet  and  AP2  Mandates  class  diagram  
59  


## Page 70

Audit  Transaction  and  Monitoring  
Udeshika  P  S  ([REDACTED:student-id]).  Figure  C.16  illustrates  source  event  submission,  Audit  
validation
 
and
 
conditional
 
append
 
of
 
valid
 
events.
 
 
Figure  C.16:  Audit  Transaction  and  Monitoring  use  case  diagram  
60  


## Page 71

Audit  Transaction  and  Monitoring  
Udeshika  P  S  ([REDACTED:student-id]).  Figure  C.17  illustrates  audit  events,  optional  context  links  
and
 
proposed
 
read-only
 
projections.
 
 
Figure  C.17:  Audit  Transaction  and  Monitoring  entity  relationship  diagram  
61  


## Page 72

Audit  Transaction  and  Monitoring  
Udeshika  P  S  ([REDACTED:student-id]).  Figure  C.18  illustrates  event  validation,  rejection  or  append,  
and
 
authorized
 
timeline
 
inspection.
 
 
Figure  C.18:  Audit  Transaction  and  Monitoring  activity  diagram  
62  


## Page 73

Audit  Transaction  and  Monitoring  
Udeshika  P  S  ([REDACTED:student-id]).  Figure  C.19  illustrates  event  ingestion  and  authorized  
search
 
across
 
Audit,
 
storage
 
and
 
health
 
interfaces.
 
 
Figure  C.19:  Audit  Transaction  and  Monitoring  sequence  diagram  
63  


## Page 74

Audit  Transaction  and  Monitoring  
Udeshika  P  S  ([REDACTED:student-id]).  Figure  C.20  illustrates  AuditEvent  with  an  explicit  outcome  
attribute
 
and
 
proposed
 
service
 
relationships.
 
 
Figure  C.20:  Audit  Transaction  and  Monitoring  class  diagram  
64  


## Page 75

Mock  Bank  and  Payment  
Kamburawala  K.K.D.S.V.  ([REDACTED:student-id]).  Figure  C.21  illustrates  mandatory  evidence  and  
idempotency
 
checks
 
with
 
guarded
 
new,
 
replay
 
and
 
conflict
 
outcomes.
 
 
Figure  C.21:  Mock  Bank  and  Payment  use  case  diagram  
65  


## Page 76

Mock  Bank  and  Payment  
Kamburawala  K.K.D.S.V.  ([REDACTED:student-id]).  Figure  C.22  illustrates  accounts,  transactions,  
optional
 
approved
 
ledger
 
entries
 
and
 
success
 
receipts.
 
 
Figure  C.22:  Mock  Bank  and  Payment  entity  relationship  diagram  
66  


## Page 77

Mock  Bank  and  Payment  
Kamburawala  K.K.D.S.V.  ([REDACTED:student-id]).  Figure  C.23  illustrates  payment  checks  and  
explicit
 
audit
 
and
 
result
 
handling
 
for
 
success,
 
rejection,
 
decline
 
and
 
replay.
 
 
Figure  C.23:  Mock  Bank  and  Payment  activity  diagram  
67  


## Page 78

Mock  Bank  and  Payment  
Kamburawala  K.K.D.S.V.  ([REDACTED:student-id]).  Figure  C.24  illustrates  atomic  key  
classification,
 
alternative
 
decisions
 
and
 
result
 
delivery
 
without
 
repeat
 
execution.
 
 
Figure  C.24:  Mock  Bank  and  Payment  sequence  diagram  
68  


## Page 79

Mock  Bank  and  Payment  
Kamburawala  K.K.D.S.V.  ([REDACTED:student-id]).  Figure  C.25  illustrates  proposed  Bank,  account,  
PaymentTransaction,
 
idempotency,
 
ledger
 
and
 
receipt
 
concepts.
 
 
Figure  C.25:  Mock  Bank  and  Payment  class  diagram  
69  


## Page 80

Appendix  D  
UI
 
Prototype
 
Screens
 
D.1  Shopper  workspace  
Figure  D.1  is  an  earlier  Google  Stitch  and  HTML  mockup  retained  from  the  
eleven-screen
 
prototype.
 
It
 
shows
 
request
 
capture,
 
candidate
 
selection
 
and
 
checkout
 
handoff.
 
The
 
current
 
Figma
 
Shopping
 
flow
 
uses
 
the
 
shared
 
collapsible
 
application
 
shell;
 
a
 
fresh
 
current
 
frame
 
export
 
is
 
still
 
required.
 
Related
 
requirements:
 
FR-02,
 
FR-03,
 
FR-04,
 
FR-07.
 
 Enlarged  detail  
 
Figure  D.1:  Earlier  Shopper  workspace  mockup  and  enlarged  detail  
70  


## Page 81

D.2  Shopping  activity  and  intent  guardrails  
Figure  D.2  is  an  earlier  Google  Stitch  and  HTML  mockup  of  the  activity  and  intent  
view.
 
It
 
retains
 
sample
 
constraints
 
and
 
journey
 
progress.
 
The
 
current
 
Figma
 
design
 
keeps
 
this
 
function
 
within
 
the
 
Shopping
 
module
 
flow,
 
but
 
its
 
statuses
 
remain
 
illustrative
 
until
 
produced
 
by
 
integrated
 
services.
 
Related
 
requirements:
 
FR-02,
 
FR-03.
 
 Enlarged  detail  
 
Figure  D.2:  Earlier  Shopping  activity  and  intent  mockup  and  enlarged  detail  
71  


## Page 82

D.3  Merchant  storefront  and  active  cart  
Figure  D.3  is  an  earlier  Google  Stitch  and  HTML  mockup  of  the  Merchant  storefront  
and
 
active
 
cart.
 
It
 
presents
 
catalogue
 
candidates,
 
stock
 
states
 
and
 
an
 
expiring
 
cart.
 
The
 
current
 
Figma
 
Merchant
 
flow
 
continues
 
to
 
distinguish
 
reservation
 
from
 
final
 
order
 
completion.
 
Related
 
requirements:
 
FR-04,
 
FR-05,
 
FR-06.
 
 Enlarged  detail  
 
Figure  D.3:  Earlier  Merchant  storefront  and  active  cart  mockup  and  enlarged  
detail
 
72  


## Page 83

D.4  Merchant  inventory  and  order  administration  
Figure  D.4  is  an  earlier  Google  Stitch  and  HTML  mockup  of  Merchant  inventory  and  
order
 
administration.
 
It
 
illustrates
 
inventory,
 
reserved
 
checkout
 
and
 
completed-order
 
states.
 
The
 
current
 
Figma
 
design
 
revises
 
this
 
module,
 
while
 
changed-price
 
controls
 
remain
 
demonstration
 
previews
 
rather
 
than
 
evidence
 
of
 
an
 
inventory
 
API.
 
Related
 
requirements:
 
FR-05,
 
FR-06,
 
FR-13,
 
FR-17.
 
 Enlarged  detail  
 
Figure  D.4:  Earlier  Merchant  inventory  and  orders  mockup  and  enlarged  detail  
73  


## Page 84

D.5  Wallet  trusted  purchase  review  
Figure  D.5  is  an  earlier  Google  Stitch  and  HTML  mockup  of  trusted  Wallet  review.  
The
 
current
 
Figma
 
flow
 
clarifies
 
exact-term
 
approval
 
and
 
the
 
later
 
payment-pending
 
state.
 
Approval
 
remains
 
a
 
prototype
 
interaction
 
until
 
connected
 
to
 
authoritative
 
records
 
and
 
verification.
 
Related
 
requirements:
 
FR-07,
 
FR-08,
 
FR-09.
 
 Enlarged  detail  
 
Figure  D.5:  Earlier  Wallet  trusted  review  mockup  and  enlarged  detail  
74  


## Page 85

D.6  Wallet  mandate  vault  and  verifier  
Figure  D.6  is  an  earlier  Google  Stitch  and  HTML  mockup  of  the  Wallet  mandate  and  
verification
 
view.
 
The
 
current
 
Figma
 
Wallet
 
flow
 
retains
 
evidence
 
inspection,
 
but
 
pre-approval
 
merchant
 
evidence
 
remains
 
distinct
 
from
 
an
 
approved
 
CheckoutMandate.
 
A
 
displayed
 
status
 
does
 
not
 
establish
 
cryptographic
 
verification.
 
Related
 
requirements:
 
FR-08,
 
FR-09,
 
FR-10.
 
 Enlarged  detail  
 
Figure  D.6:  Earlier  Wallet  mandate  and  verifier  mockup  and  enlarged  detail  
75  


## Page 86

D.7  Mock  Bank  account  and  digital  receipts  
Figure  D.7  is  an  earlier  Google  Stitch  and  HTML  mockup  of  mock  accounts  and  
digital
 
receipts.
 
The
 
current
 
Figma
 
Bank
 
flow
 
retains
 
account
 
and
 
receipt
 
views
 
using
 
sample
 
balances,
 
limits
 
and
 
outcomes.
 
These
 
displays
 
are
 
not
 
measured
 
execution
 
results.
 
Related
 
requirements:
 
FR-11,
 
FR-12.
 
 Enlarged  detail  
 
Figure  D.7:  Earlier  Mock  Bank  accounts  and  receipts  mockup  and  enlarged  
detail
 
76  


## Page 87

D.8  Mock  Bank  authorization  and  ledger  
Figure  D.8  is  an  earlier  Google  Stitch  and  HTML  mockup  of  authorization,  ledger  and  
replay
 
information.
 
The
 
current
 
Figma
 
Bank
 
flow
 
adds
 
revised
 
decision
 
and
 
failure
 
previews.
 
Implementation
 
must
 
still
 
distinguish
 
a
 
decision
 
from
 
a
 
ledger
 
mutation
 
and
 
prevent
 
a
 
second
 
debit
 
for
 
a
 
matching
 
replay.
 
Related
 
requirements:
 
FR-11,
 
FR-12,
 
FR-16;
 
NFR-05.
 
 Enlarged  detail  
 
Figure  D.8:  Earlier  Mock  Bank  authorization  and  ledger  mockup  and  enlarged  
detail
 
77  


## Page 88

D.9  Audit  trace  timeline  
Figure  D.9  is  an  earlier  Google  Stitch  and  HTML  mockup  of  the  audit  timeline.  The  
current
 
Figma
 
Audit
 
flow
 
retains
 
an
 
end-to-end
 
trace
 
across
 
shopping,
 
approval,
 
payment
 
and
 
order
 
states.
 
Actual
 
events
 
must
 
carry
 
explicit
 
outcomes
 
and
 
be
 
validated
 
by
 
the
 
Audit
 
service.
 
Related
 
requirements:
 
FR-14,
 
FR-15.
 
 Enlarged  detail  
 
Figure  D.9:  Earlier  Audit  trace  timeline  mockup  and  enlarged  detail  
78  


## Page 89

D.10  Audit  health  and  failure  rejections  
Figure  D.10  is  an  earlier  Google  Stitch  and  HTML  mockup  of  health  and  rejection  
information.
 
The
 
current
 
Figma
 
Audit
 
flow
 
revises
 
negative-case
 
previews
 
and
 
service-status
 
presentation.
 
Displayed
 
timings
 
and
 
health
 
indicators
 
remain
 
sample
 
telemetry,
 
not
 
performance
 
or
 
availability
 
measurements.
 
Related
 
requirements:
 
FR-14,
 
FR-15,
 
FR-16.
 
 Enlarged  detail  
 
Figure  D.10:  Earlier  Audit  health  and  rejection  mockup  and  enlarged  detail  
79  


## Page 90

D.11  Shared  administrative  demo  controls  
Figure  D.11  is  an  earlier  Google  Stitch  and  HTML  mockup  of  administrative  
demonstration
 
controls.
 
The
 
current
 
Figma
 
design
 
consolidates
 
shared
 
administration
 
around
 
fixtures
 
A-F,
 
guarded
 
reset
 
and
 
status
 
inspection.
 
These
 
are
 
design
 
previews,
 
and
 
their
 
navigation
 
location
 
does
 
not
 
transfer
 
domain-reset
 
ownership
 
to
 
Audit.
 
Related
 
requirements:
 
FR-01,
 
FR-17.
 
 Enlarged  detail  
 
Figure  D.11:  Earlier  shared  administration  controls  mockup  and  enlarged  detail  
80  


## Page 91

Appendix  E  
Remaining
 
Work
 
and
 
Evaluation
 
Plan
 
E.1  Work  allocation  and  remaining  milestones  
The  final  proposal  assigns  each  member  a  component  and  an  equal  planned  share  of  
team
 
effort
 
[2].
 
Table
 
E.1
 
sets
 
out
 
the
 
remaining
 
activities
 
and
 
their
 
expected
 
evidence.
 
Dates
 
are
 
retained
 
from
 
the
 
proposal
 
baseline
 
pending
 
confirmation
 
against
 
Faculty
 
notices.
 
They
 
do
 
not
 
establish
 
that
 
work
 
has
 
been
 
completed.
 
Table  E.1:  Remaining  development  and  reporting  plan  
Period  or  milestone  
Intended  work  Evidence  to  retain  
After  interim  design  review  
Confirm  contracts,  protocol  versions  and  schema  decisions;  begin  the  integrated  baseline.  
Reviewed  contracts,  issues  and  runnable  component  increments.  
October  to  December  2026  
Develop  services  and  frontend;  integrate  approval,  payment  and  audit;  automate  checks.  
Commits,  reviews,  fixtures,  integration  outputs  and  deployment  records.  
21  December  2026  
Proposal  baseline  codebase  submission  for  code  review.  
Submitted  version  and  reviewer  feedback.  
January  to  February  2027  
Exercise  negative  cases,  performance,  usability  and  recovery;  address  feedback.  
Reproducible  results  with  environment  and  test  versions.  
15  February  2027  
Proposal  baseline  draft  final-report  submission.  
Reviewed  draft  and  remaining  issues.  
20  February  2027  
Proposal  baseline  company  feedback  and  supervisor  records.  
Completed  records  and  feedback.  
1  March  2027  
Proposal  baseline  final  report  and  presentation.  
Final  artifacts  and  repeatable  demonstration.  
81  

## Page 92

E.2  Functional  and  failure  scenarios  
Table  E.2  records  proposed  test  scenarios  and  expected  outcomes.  No  scenario  is  
reported
 
as
 
passed.
 
An
 
execution
 
should
 
retain
 
its
 
input
 
fixtures,
 
service
 
responses,
 
identifiers,
 
before-and-after
 
state
 
and
 
audit
 
outcomes.
 
Concurrent
 
retries
 
also
 
need
 
testing
 
once
 
persistent
 
processing
 
has
 
been
 
implemented.
 
Table  E.2:  Proposed  evaluation  scenarios  and  expected  results  
Scenario  Input  or  action  Expected  result  Trace  
T01  Approved  purchase  
Valid  checkout,  explicit  approval  and  sufficient  funds.  
One  approved  decision/debit/ledger  entry  and  receipt;  one  order  completion.  
FR-07  to  FR-14  
T02  Approval  rejected  
Shopper  rejects  the  exact  terms.  
No  payment  execution  or  completed  order;  rejection  is  visible.  
FR-07,  FR-16  
T03  Changed  checkout  
Alter  price  or  other  bound  terms.  
Rejection  or  renewed  approval;  no  use  of  stale  authority.  
FR-05,  FR-08,  FR-10  
T04  Expired  evidence  
Use  expired  checkout  or  payment  evidence.  
Structured  rejection,  no  debit  and  an  audit  outcome.  
FR-10,  FR-16  
T05  Invalid  signature  
Alter  signed  content  or  signature.  
Deterministic  rejection  without  financial  state  change.  
FR-10,  FR-16  
T06  Insufficient  funds  or  limits  
Use  valid  evidence  but  an  ineligible  account.  
Recorded  decline/rejection;  no  approved  debit  or  ledger  mutation.  
FR-11,  FR-12  
T07  Matching  replay  
Submit  the  same  key  and  request  again,  including  concurrently.  
Stored  outcome  returned;  no  second  ledger  entry  or  order  completion.  
FR-11;  NFR-05  
T08  Conflicting  key  reuse  
Reuse  the  key  with  changed  request  data.  
Conflict  rejection  without  payment  execution.  
FR-11,  FR-16  
82  

## Page 93

Scenario  Input  or  action  Expected  result  Trace  
T09  Repeated  result  delivery  
Deliver  a  valid  success  to  Merchant  again.  
Existing  order  returned;  inventory  unchanged  by  the  replay.  
FR-13;  NFR-05  
T10  Unauthorized  action  
Use  a  role  without  permission  for  a  protected  function.  
Access  denied;  protected  state  remains  unchanged.  
FR-01,  FR-16  
T11  Audit  validation  
Submit  valid  and  incomplete  events.  
Valid  complete  events  append;  invalid  events  reject;  outcomes  remain  visible.  
FR-14,  FR-15  
T12  Administrative  scenario  
Use  authorized  and  unauthorized  reset/scenario  requests.  
Only  authorized  team  role  can  prepare  documented  mock  state.  
FR-17  
E.3  Quality  targets  and  recording  results  
Performance  tests  will  use  the  proposal  target  of  25  concurrent  demo  users,  with  at  
least
 
95%
 
of
 
non-language-model
 
requests
 
completing
 
within
 
two
 
seconds.
 
Critical
 
backend
 
logic
 
has
 
a
 
target
 
of
 
at
 
least
 
75%
 
statement
 
coverage,
 
and
 
fallback
 
restoration
 
has
 
a
 
ten-minute
 
target.
 
Measurements
 
require
 
a
 
runnable
 
integrated
 
application
 
and
 
records
 
of
 
the
 
hardware,
 
configuration,
 
datasets,
 
tool
 
versions
 
and
 
observed
 
failures.
 
A  usability  review  should  check  whether  shoppers  can  identify  the  merchant,  amount  
and
 
constraints,
 
understand
 
the
 
approval
 
decision,
 
operate
 
keyboard
 
controls
 
and
 
interpret
 
rejection
 
messages.
 
Security
 
and
 
reliability
 
evaluation
 
must
 
include
 
negative
 
and
 
concurrent
 
cases.
 
Screenshots
 
can
 
illustrate
 
an
 
outcome,
 
but
 
responses,
 
assertions
 
and
 
state
 
evidence
 
are
 
needed
 
to
 
establish
 
what
 
the
 
services
 
actually
 
did.
 
83  
