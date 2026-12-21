import { spawn } from "node:child_process";
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { adminToken, apiOrigin, apiPort, markerPath, walletToken, webOrigin, webPort } from "./settings.mjs";

const sanduni = dirname(dirname(fileURLToPath(import.meta.url)));
const kind = process.argv[2];
if (kind !== "backend" && kind !== "frontend") throw new Error("Expected backend or frontend.");

// Only pass operating-system and interpreter settings to the test servers.
// In particular, no integration credentials, provider settings, or .env files.
const systemKeys = new Set([
  "PATH", "SYSTEMROOT", "WINDIR", "COMSPEC", "PATHEXT", "HOME", "USERPROFILE",
  "LOCALAPPDATA", "APPDATA", "TEMP", "TMP", "TMPDIR", "LANG", "LC_ALL", "CI",
]);
const systemEnv = Object.fromEntries(
  Object.entries(process.env).filter(([name]) => systemKeys.has(name.toUpperCase()))
);
const python = process.env.E2E_PYTHON || "python";
const marker = markerPath(kind);

function mark() {
  writeFileSync(marker, JSON.stringify({ pid: process.pid }), "utf8");
}

function unmark() {
  try {
    if (JSON.parse(readFileSync(marker, "utf8")).pid === process.pid) rmSync(marker);
  } catch {
    // A forced shutdown or a subsequent server may already have removed it.
  }
}

process.on("exit", unmark);

if (kind === "backend") {
  const databaseDir = mkdtempSync(join(tmpdir(), "agentpay-e2e-db-"));
  const database = join(databaseDir, "test.db").replaceAll("\\", "/");
  const env = {
    ...systemEnv,
    DATABASE_URL: `sqlite:///${database}`,
    ADMIN_TOKEN: adminToken,
    MERCHANT_SIGNING_SECRET: "e2e-merchant-signing-secret-not-real",
    TRUSTED_SURFACE_SIGNING_SECRET: "e2e-wallet-signing-secret-not-real",
    MERCHANT_KEY_ID: "e2e-merchant-key",
    TRUSTED_SURFACE_KEY_ID: "e2e-wallet-key",
    SHOPPING_SERVICE_TOKEN: "e2e-shopping-token",
    MERCHANT_SERVICE_TOKEN: "e2e-merchant-token",
    WALLET_SERVICE_TOKEN: walletToken,
    BANK_SERVICE_TOKEN: "e2e-bank-token",
    AUDIT_SERVICE_TOKEN: "e2e-audit-token",
    DEMO_WALLET_ACCOUNT_ID: "account-demo",
    AGENTPAY_CATALOGUE: "full",
    CORS_ORIGINS: webOrigin,
  };
  const child = spawn(python, ["-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", String(apiPort)], {
    cwd: join(sanduni, "backend"),
    env,
    stdio: "inherit",
  });
  mark();
  const cleanup = () => rmSync(databaseDir, { recursive: true, force: true });
  child.on("error", () => {
    console.error("Could not start Python. Activate the backend environment or set E2E_PYTHON.");
    cleanup();
    process.exit(1);
  });
  child.on("exit", code => {
    cleanup();
    process.exit(code ?? 0);
  });
  for (const signal of ["SIGINT", "SIGTERM"]) process.on(signal, () => child.kill(signal));
} else {
  // Vite's programmatic API lets us disable dotenv loading entirely.
  for (const name of Object.keys(process.env)) delete process.env[name];
  Object.assign(process.env, systemEnv, {
    VITE_API_BASE: `${apiOrigin}/api`,
    RAYON_NUM_THREADS: "2",
  });
  const frontend = join(sanduni, "frontend");
  const requireFrontend = createRequire(join(frontend, "package.json"));
  const { createServer } = await import(pathToFileURL(requireFrontend.resolve("vite")).href);
  const server = await createServer({
    root: frontend,
    envDir: false,
    server: { host: "localhost", port: webPort, strictPort: true },
  });
  await server.listen();
  mark();
  for (const signal of ["SIGINT", "SIGTERM"]) {
    process.on(signal, async () => {
      await server.close();
      process.exit(0);
    });
  }
}
