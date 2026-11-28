# Fresh validation — 29 October 2026

| Check | Result | Scope and limits |
|---|---|---|
| Backend `python -m pytest -q` | 4 passed, 1 warning; 1.95 seconds reported | Existing happy-path/replay/order-once, key conflict, insufficient-funds/no-ledger and admin protection tests. Ran in an ignored copy of app/tests with separate test DB. |
| Frontend `npm test` | 1 test file, 1 test passed; 59.93 seconds reported | Existing shell test checks the five workspace buttons. It is not complete frontend or end-to-end coverage. |
| Frontend `npm run build` | Passed | TypeScript build and Vite 8.3.5 production bundle, 17 transformed modules. Generated build output remains ignored. |
| Source/table/route introspection | 17 tables; 27 API operations | Imported app with an in-memory URL and did not start lifespan or mutate working data. OpenAPI and schema snapshots are included. |

Backend warning: Starlette TestClient references deprecated `anyio.abc.BlockingPortal`; dependency compatibility warning only, not a test failure. The test installation used an ignored `tmp/knowledge-test-deps` directory. Direct requirements remained unchanged; actual resolved versions are in dependency-versions.json.

No Docker/PostgreSQL startup, Choreo deployment, load, concurrency, complete authorization, accessibility, security or AP2-conformance test was performed. Original browser-smoke/diagram-layout validation remains historical reported evidence, not freshly rerun work. No new tests were added for this archival-only change.
