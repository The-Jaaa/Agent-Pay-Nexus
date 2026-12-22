# AgentPay code standards

## Naming and layers

- Python functions and variables use `snake_case`; classes and React components use `PascalCase`.
- TypeScript functions and variables use `camelCase`; shared constants use `UPPER_CASE`.
- Routers handle HTTP validation, responses and caller boundaries. Services contain business rules, and models describe persisted data. Keep the existing API and database contracts stable.
- Reuse the string enums and limits from `backend/app/constants.py`. Use their existing string values when persisting or returning a status.

## API errors and documentation

- Handled API errors keep the existing JSON format, `{"detail": "Message", "code": "error_code"}`, with the appropriate HTTP status. Use the shared transport error helpers and retain existing error codes.
- Give modules and public functions/classes concise docstrings explaining their purpose, inputs, returns and relevant errors. Use short JSDoc for exported TypeScript functions.
- Comment non-obvious decisions, invariants and security boundaries. Keep credentials out of comments, logs, commits and examples.

## Code quality checks

From `Sanduni/backend` with the backend Python environment active:

```sh
python -m pip install -r requirements-dev.txt
ruff check app
ruff format --check app
```

From `Sanduni/frontend`:

```sh
npm ci
npm ci --prefix linting
npm run format:check
npm run lint
```

The CI lint job runs these four checks. Prettier and ESLint check `src` and skip `*.test.tsx` and `test-setup.ts`. Prettier detects the line ending in each file so both LF and CRLF checkouts work.

## Local formatting and linting

During a component review, target only that component's files. From `Sanduni/backend`, run the following for a Python file.

```sh
python -m ruff format app/constants.py
python -m ruff check --fix app/constants.py
```

From `Sanduni/frontend`, use `npm run format` to format the same files checked by `npm run format:check`, or target a single file.

```sh
npx prettier --write src/api.ts
node linting/node_modules/eslint/bin/eslint.js src/api.ts
```

The linting package has its own lockfile and compatible TypeScript compiler so the application's TypeScript version and runtime dependencies are preserved. Use `VITE_API_BASE` for the frontend API base URL at build time; the default local endpoint and Docker's same-origin endpoint are unchanged.

Run the backend, frontend and E2E checks described in the [README](../README.md#testing) before opening a PR.
