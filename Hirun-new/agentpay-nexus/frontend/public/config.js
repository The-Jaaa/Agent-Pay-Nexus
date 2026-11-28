// Runtime configuration for the AgentPay Nexus web app.
// Locally this file is served as-is. On Choreo, add a file mount at the path where this file is
// served (see CHOREO_DEPLOYMENT.md) so each environment gets its own values without a rebuild.
// Everything here is visible in the browser: never put real secrets in it.
window.configs = {
  // Base URL of the API, including the /api prefix locally. On Choreo use the connection URL
  // of the API component (the /choreo-apis/... relative path when managed sign-in is enabled).
  apiUrl: "http://localhost:8000/api",
  // true when the Choreo web app has managed authentication (sign-in) enabled.
  managedAuth: false,
  // Demo-only role tokens. Choreo deployments should rotate these via the API's config form.
  auditToken: "agentpay-demo-auditor",
  adminToken: "agentpay-demo-admin",
};
