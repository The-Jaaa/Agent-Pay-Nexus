import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

function port(name, fallback) {
  const value = Number(process.env[name] ?? fallback);
  if (!Number.isInteger(value) || value < 1 || value > 65535) {
    throw new Error(`${name} must be a valid TCP port.`);
  }
  return value;
}

export const apiPort = port("E2E_API_PORT", 8000);
export const webPort = port("E2E_WEB_PORT", 5173);
if (apiPort === webPort) throw new Error("The E2E servers need distinct ports.");
export const apiOrigin = `http://127.0.0.1:${apiPort}`;
export const webOrigin = `http://localhost:${webPort}`;
export const adminToken = "e2e-admin-token";
export const walletToken = "e2e-wallet-token";

// Mark servers started by this launcher, including locally reused servers.
// A running demo or an unrelated Vite server must never receive a test reset.
const checkout = createHash("sha256").update(import.meta.url).digest("hex").slice(0, 12);
export function markerPath(kind) {
  const portNumber = kind === "backend" ? apiPort : webPort;
  return join(tmpdir(), `agentpay-e2e-${checkout}-${kind}-${portNumber}.json`);
}

export function assertTestServer(kind) {
  try {
    const { pid } = JSON.parse(readFileSync(markerPath(kind), "utf8"));
    if (!Number.isInteger(pid) || pid <= 0) throw new Error("Invalid process");
    process.kill(pid, 0);
  } catch {
    throw new Error(
      `Port ${kind === "backend" ? apiPort : webPort} is not owned by an AgentPay E2E server. ` +
      "Stop the unrelated server or use E2E_API_PORT and E2E_WEB_PORT."
    );
  }
}
