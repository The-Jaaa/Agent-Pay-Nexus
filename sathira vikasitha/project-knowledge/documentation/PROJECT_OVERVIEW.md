# Project overview

AgentPay Nexus (also called AgentOps in earlier requests) is a university Software Engineering project for a five-member team, Group 30, planned over one year. Its purpose is a human-present, agent-assisted shopping and simulated payment reference flow. A shopping request expresses intent; spending authority requires explicit approval of the exact purchase terms.

The conceptual purchase journey is: request → merchant offers → price/stock validation → expiring checkout → trusted Wallet review → user-authorized evidence → deterministic Mock Bank decision → receipt/result → validated order completion → correlated audit trail.

All products, identities, accounts and money are simulated. Real banking and autonomous spending are outside the documented baseline. AP2 conformance, real identity credentials, real LLM integration and production deployment are not established by the local MVP.

## Team ownership

| Member | Current documented component |
|---|---|
| Jayalath J.H.P.H.K. | Conversational Shopping Agent |
| Dahamsa WKMS | Merchant and Cart |
| Seneviratne MVTP | Secure Wallet and AP2 Mandates |
| Udeshika P S | Audit, Transaction and Monitoring |
| Kamburawala K.K.D.S.V. | Mock Bank and Payment |

Each member is intended to implement frontend, backend and database/query work for that component. Integration, testing, documentation, reviews and deployment are shared duties. The common generated MVP is not evidence of five separate students' authorship. See `agentpay-nexus/WORK_DISTRIBUTION.md` and [the ownership evolution](../development/DECISION_LOG.md).

The two ChatGPT conversations contain Merchant presentation guidance, while the later Codex 2FA/viva conversation identifies the user as Jayalath and discusses Shopper presentation. Treat these as separate historical contexts; confirm a person's current assessed responsibility before assigning new work.

## Current deliverables

The workspace contains a runnable React/FastAPI/SQLAlchemy MVP, requirements analysis, proposal/report revisions, overall UML/state/EER/use-case diagrams, 25 individual contribution diagrams, Figma references, viva guides and demo-video materials. Many report versions describe a pre-implementation team milestone, while the local MVP was later generated on 22 October. These are different evidence categories, not proof that all planned team work is finished.

Primary sources: current application README and source; workload conversation `01a025fb-4e78-7102-9884-ffa1070a0873`; contribution conversation `01a15300-a208-7ff0-895e-a2d1a9973d10`; source requirements tables in `scripts/build_interim_report.py` and `scripts/build_requirement_analysis.py`; archived proposal text.
