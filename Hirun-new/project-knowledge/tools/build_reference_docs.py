"""Generate reference tables from actual source and the initial evidence snapshot."""
import ast
import datetime as dt
import hashlib
import importlib.metadata
import json
import os
import pathlib
import sys
from archive_sessions import Sanitizer

ROOT=pathlib.Path(__file__).resolve().parents[2]
K=ROOT/'project-knowledge'


def write(rel,text):
    p=K/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text,encoding='utf-8',newline='\n')


def literal_assign(path,names):
    out={}
    for node in ast.parse(path.read_text(encoding='utf-8')).body:
        if isinstance(node,ast.Assign):
            for target in node.targets:
                if isinstance(target,ast.Name) and target.id in names:out[target.id]=ast.literal_eval(node.value)
    return out


def main():
    req=literal_assign(ROOT/'scripts/build_interim_report.py',{'FR','NFR'})
    analysis=ast.parse((ROOT/'scripts/build_requirement_analysis.py').read_text(encoding='utf-8'))
    extras={}
    for node in analysis.body:
        if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name) and node.targets[0].id in {'BR_ROWS','DATA_ROWS','FAIL_ROWS','AMBIG_ROWS'}:
            extras[node.targets[0].id]=ast.literal_eval(node.value)
    coverage=[
        'Partial: admin-token gate only; five UI views are not role authentication.',
        'Partial: original query/budget/constraints stored; no LLM interpretation.',
        'Partial: progress records and reads; no streaming transport.',
        'Partial: catalogue q/max_price API; UI only applies budget.',
        'Partial: cart/checkout price and stock checked; no reservation or full approval-time recheck.',
        'Partial: checkout/currency/total/expiry; evidence lacks complete item/constraint snapshot.',
        'Partial: explicit approve/reject; exact item/merchant/constraints review is incomplete.',
        'Partial: local signed mandate/hash records; receiving Merchant JWT validation absent.',
        'Partial: user-authorized demo HMAC evidence; selected credential not fully bound/owned.',
        'Partial: HMAC/status checks and approval expiry; full schema/version/identity/binding verification absent.',
        'Implemented for tested serial cases: status/balance/limits/key checks; concurrency unproven.',
        'Implemented for tested approved/declined cases: transaction and ledger/receipt; no pending result path.',
        'Partial: stored approved transaction and serial once-only guard; full external-result validation absent.',
        'Partial: trace/transaction/component/action/outcome/timestamp; actor and full event coverage absent.',
        'Partial: filtered events and simplified health; no real independent component monitoring.',
        'Partial: several rejection paths; auth/state/expiry/tamper/concurrency gaps remain.',
        'Partial: protected resets/prepare/scenarios; admin audit/recovery completeness unverified.',
    ]
    ncoverage=[
        'Not demonstrated: local HTTP/demo keys and limited access control.',
        'Partial: deterministic local rules; complete evidence/state controls missing.',
        'Partial: events persist, but resettable and incomplete; no immutable retention.',
        'Unverified: no 25-user latency/load test.',
        'Partial: replay/conflict/once-only serial tests pass; parallel safety unverified.',
        'Partial: FKs/uniques/transactions; state/race/negative-balance guarantees incomplete.',
        'Unverified: no Choreo health/recovery or ten-minute fallback drill.',
        'Partial: visible controls/errors; exact-term/keyboard/accessibility validation incomplete.',
        'Partial: tests/interfaces exist; no coverage measurement, CI or full modular decomposition.',
        'Configuration only: Dockerfiles/Compose; Choreo and cross-platform startup unverified.',
        'Partial: REST/OpenAPI; no pinned AP2 schema version or A2A/MCP implementation.',
        'Partial: mock fixtures; redaction is shallow and no exhaustive log-leak test.',
        'Partial: trace-linked records and simplified health; every-request trace/real probes absent.',
    ]
    lines=['# Requirements and traceability','','**Documented intention:** the exact 17 FR and 13 NFR statements below come from the existing interim-report source (`scripts/build_interim_report.py`). The detailed requirement-analysis source supplies acceptance criteria, business rules, assumptions and ambiguity notes. Neither source is silently promoted to completed code.','','**Verified coverage:** based on current `main.py`, `models.py`, request schemas, frontend and existing tests. Partial does not mean production-ready.','','## Functional requirements','','| ID | Requirement | Owner | Current coverage |','|---|---|---|---|']
    for (id,name,desc,owner),status in zip(req['FR'],coverage):lines.append(f'| {id} — {name} | {desc} | {owner} | {status} |')
    lines+=['','## Non-functional requirements','','| ID | Requirement | Current coverage |','|---|---|---|']
    for (id,name,desc),status in zip(req['NFR'],ncoverage):lines.append(f'| {id} — {name} | {desc} | {status} |')
    for key,title in [('BR_ROWS','Business rules'),('AMBIG_ROWS','Recorded requirement ambiguities'),('FAIL_ROWS','Required failure behavior')]:
        lines+=['','## '+title,'']
        for r in extras[key]:lines.append('- '+' — '.join(str(x) for x in r))
    lines+=['','## Scope and source limits','','Human-present simulated purchasing is the baseline. No real-money banking, autonomous spending, KYC/card settlement model or production credential custody is established. Earlier wording and design variants remain in the archive; use the decision log to trace corrections. Detailed acceptance criteria and rationale are preserved in `supporting-artifacts/document-text/` and the original requirement-analysis script. No complete requirement satisfaction or original-document authenticity beyond recorded hashes is asserted.','']
    write('documentation/REQUIREMENTS.md','\n'.join(lines))
    write('evidence/requirements-source.json',json.dumps({'FR':req['FR'],'NFR':req['NFR'],**extras},ensure_ascii=False,indent=2)+'\n')
    # Import with an in-memory connection and no lifespan to inspect metadata only.
    os.environ['DATABASE_URL']='sqlite:///:memory:'
    sys.path.insert(0,str(ROOT/'agentpay-nexus/backend'))
    from app.main import app
    from app.database import Base
    openapi=app.openapi()
    write('evidence/openapi.json',json.dumps(openapi,ensure_ascii=False,indent=2)+'\n')
    tables=[];lines=['# Physical MVP database','','Generated from SQLAlchemy metadata in `backend/app/models.py`. There are **17 tables**. This describes the current local schema, not every conceptual entity in the ER/EER diagrams. Startup uses `create_all`; no versioned migrations exist.','','SQLite is the default; PostgreSQL is configured through Compose. SQLite foreign-key enforcement is not explicitly enabled with PRAGMA. Money columns use Numeric(12,2), while API views convert Decimal to float. Datetime timezone handling includes an approval-time fallback for SQLite-naive timestamps.','','Unique constraints include session trace, cart per session, checkout per cart/hash, approval per checkout, order per checkout/payment transaction, global payment idempotency key, ledger/receipt per transaction and receipt reference. There are no explicit database CHECK constraints for nonnegative balances or stock.','','## Relationships and indexes','']
    for table in Base.metadata.sorted_tables:
        cols=[]
        lines+=['## '+table.name,'','| Column | Type | Null | PK | Foreign key |','|---|---|---|---|---|']
        for c in table.columns:
            fks=[str(f.target_fullname) for f in c.foreign_keys]
            col={'name':c.name,'type':str(c.type),'nullable':c.nullable,'primary_key':c.primary_key,'unique':c.unique,'foreign_keys':fks,'default':str(c.default.arg) if c.default is not None and not callable(c.default.arg) else ('callable default' if c.default is not None else None)}
            cols.append(col);lines.append(f'| {c.name} | {c.type} | {c.nullable} | {c.primary_key} | {", ".join(fks) or "—"} |')
        cons=[{'name':c.name,'kind':type(c).__name__,'columns':[x.name for x in c.columns]} for c in table.constraints]
        inds=[{'name':i.name,'unique':i.unique,'columns':[c.name for c in i.columns]} for i in table.indexes]
        lines+=['','Constraints: '+('; '.join(f'{x["kind"]}({", ".join(x["columns"])})' for x in cons)), '', 'Indexes: '+('; '.join(f'{x["name"]}({", ".join(x["columns"])})'+(' UNIQUE' if x['unique'] else '') for x in inds) or 'None'),'']
        tables.append({'table':table.name,'columns':cols,'constraints':cons,'indexes':inds})
    lines+=['## Conceptual versus physical design','','No separate User, Merchant, Role, InventoryReservation, IntentMandate or versioned AP2 schema table exists in this MVP. `AuditEvent.transaction_id` and `Order.payment_transaction_id` are strings rather than declared foreign keys. JSON evidence/details/constraints are stored as Text. CartItem has an ORM delete-orphan relationship; several dependent columns declare ondelete CASCADE, but database-engine behavior still needs validation. Do not migrate conceptual diagrams into production tables without a reviewed schema decision.','']
    write('documentation/DATABASE.md','\n'.join(lines));write('evidence/database-schema.json',json.dumps(tables,indent=2)+'\n')
    lines=['# API documentation','','Verified route inventory for API version 0.1.0, generated from the running application definition without opening a database or starting its lifespan. Full request schemas are in [openapi.json](../evidence/openapi.json); actual response views/errors are in `backend/app/main.py`. Most routes lack explicit response_model declarations, so OpenAPI response detail is limited.','','Base: `http://localhost:8000/api`. Swagger: `/docs`. All traffic is JSON request/response; no real-time streaming, A2A or MCP endpoint exists. Admin mutations require `X-Admin-Token`; other route families have no general authentication middleware.','','| Method | Route | Handler | Body schema | Success |','|---|---|---|---|---|']
    for path,methods in openapi['paths'].items():
        for method,op in methods.items():
            body=op.get('requestBody',{}).get('content',{}).get('application/json',{}).get('schema',{}).get('$ref','—').split('/')[-1]
            code=', '.join(c for c in op['responses'] if c.startswith('2'))
            lines.append(f'| {method.upper()} | `{path}` | {op["operationId"]} | {body} | {code} |')
    lines+=['','## Request contracts','']
    for name,schema in openapi.get('components',{}).get('schemas',{}).items():
        if name in {'ValidationError','HTTPValidationError'}:continue
        lines+=['### '+name,'','```json',json.dumps(schema,indent=2),'```','']
    lines+=['## Query and path behavior','','Products accepts `q` and `max_price`. Audit events accepts trace_id, transaction_id, component, outcome and limit (default 100; 1–500). Health and admin component names are restricted to shopping-agent, merchant, secure-wallet, mock-bank and audit. Scenario codes are A–F: happy path, insufficient funds, low limit, out of stock, replay and conflict. Scenarios E/F set fixtures; clients must still exercise the repeated/conflicting requests. Non-audit component reset clears the shared referential fixture chain; audit reset clears audit only.','','## Errors and result semantics','','Pydantic invalid input produces 422. Common lookup failures produce 404. Stock/budget/price/expiry/state or key conflicts produce 409. Invalid admin header produces 403. Bank authorization generally returns HTTP 200 with `outcome=approved|declined|rejected`; inspect outcome, reason, receipt_reference and replayed rather than interpreting HTTP 200 as payment approval. There is no implemented pending payment outcome path. Unhandled integrity errors can produce 500.','','## Minimal serial demo sequence','','1. POST shopping/sessions with query, positive budget and optional constraints.','2. GET products?max_price=150 and choose an in-stock product.','3. POST merchant/carts with session_id, product_id, quantity.','4. POST merchant/checkouts/{cart_id}.','5. POST wallet/reviews/{checkout_id}/approve with the mock credential ID.','6. Select the returned PaymentMandate ID; POST bank/authorize with account_id and an idempotency key of 8–120 characters.','7. For an approved result, POST merchant/orders/complete with transaction_id.','8. GET audit/events using trace_id; repeat authorization with identical data/key to verify replay.','','Do not expose demo administration or treat these unauthenticated reference APIs as production endpoints. Full verification obligations remain in REQUIREMENTS and KNOWN_ISSUES.','']
    write('documentation/API_DOCUMENTATION.md','\n'.join(lines))
    lock=json.loads((ROOT/'agentpay-nexus/frontend/package-lock.json').read_text())
    front={name:lock['packages'].get('node_modules/'+name,{}).get('version') for name in ['react','react-dom','vite','typescript','vitest','jsdom','@vitejs/plugin-react','@testing-library/react','@testing-library/jest-dom','@types/react','@types/react-dom']}
    back={}
    for name in ['fastapi','uvicorn','sqlalchemy','psycopg','pydantic-settings','pytest','httpx','pydantic','starlette','anyio']:
        try:back[name]=importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:back[name]='unavailable'
    write('evidence/dependency-versions.json',json.dumps({'frontend_lockfile':front,'backend_verification_environment':back,'notes':['Direct backend pins retained in requirements.txt; transitives are not locked','Frontend manifest uses latest; package-lock.json resolves exact package versions','Verification installed backend dependencies in ignored tmp/knowledge-test-deps without changing the application requirements']},indent=2)+'\n')
    # Full project-associated conversation accounting.
    m=json.loads((K/'chat-history/archive-manifest.json').read_text(encoding='utf-8'))
    lines=['# Conversation index','','Discovery: app project/recent-thread listings (50 non-pinned maximum plus pinned entries), both available archive listings, all matching local Codex metadata rows, local rollout metadata, local stored item projections and related ChatGPT read surfaces. Metadata search beyond the workspace recovered the earlier SE proposal session. No related local child/subagent relationships were found. No assumption of complete cloud/account coverage.','','**12 Codex workspace sessions discovered: 9 relevant archived, 3 unrelated bodies excluded. One additional relevant Codex session recovered from SE, plus two related ChatGPT conversations. Total: 12 relevant conversation snapshots.**','','| Created UTC | Title and transcript | ID | Source / coverage |','|---|---|---|---|']
    for e in sorted(m['conversations'],key=lambda e:e['created_utc']):
        lines.append(f'| {e["created_utc"]} | [{e["title"]}](conversations/{e["id"]}/transcript.md) | `{e["id"]}` | {e["source_kind"]}: {e["coverage"]}'+(' **In progress cutoff.**' if e.get('snapshot_in_progress') else '')+' |')
    lines+=['','## Indexed but excluded unrelated workspace sessions','','| ID | Title | Reason |','|---|---|---|']
    for e in m['excluded_workspace_sessions']:lines.append(f'| `{e["id"]}` | {e["title"].replace(chr(10)," ")} | {e["reason"]} |')
    lines+=['','## Reading original records','','Each Codex directory has metadata.json, original stored item fields in stored-items.jsonl, and a readable transcript. Five also have rollout-visible.jsonl containing message/tool records from the original rollout at a fixed byte cutoff. The rollout and projection streams overlap and can contain migration differences. Each stream preserves its original order; do not concatenate overlapping messages and count them twice. Tool outputs, code snippets and diffs remain in the structured files even when omitted from the readable message-only transcript.','','ChatGPT surface-export.json preserves every message returned by that surface and its attachment placeholders; both returned no further cursor. The surface does not expose original tool execution history or full attachment content.','','metadata.json and archive-manifest.json record source file hashes, counts, redactions, omissions and missing original rollouts. Existing source-level truncation and encoding replacement characters cannot be reconstructed. Internal engine reasoning/prompts/telemetry and inline binary media are excluded deliberately. See missing-conversations.md and the privacy record.','']
    write('chat-history/conversation-index.md','\n'.join(lines))
    # Keep original team coordination exports inert as evidence, redacting contacts.
    san=Sanitizer()
    for p in (K/'supporting-artifacts/team-repository').rglob('*'):
        if p.is_file():p.write_text(san.string(p.read_text(encoding='utf-8')),encoding='utf-8',newline='\n')
    # Correct verified table count in authored prose.
    for p in [K/'ai-handover/MASTER_CONTEXT.md',K/'development/CURRENT_PROGRESS.md']:
        t=p.read_text(encoding='utf-8').replace('Eighteen table definitions','Seventeen table definitions').replace('eighteen SQLAlchemy tables','seventeen SQLAlchemy tables');p.write_text(t,encoding='utf-8',newline='\n')
    print(json.dumps({'tables':len(tables),'api_operations':sum(len(x) for x in openapi['paths'].values()),'functional_requirements':len(req['FR']),'nonfunctional_requirements':len(req['NFR']),'conversations':len(m['conversations']),'frontend_versions':front}))


if __name__=='__main__':main()
