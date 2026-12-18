import argparse
import base64
import http.client
import json
import os
from pathlib import Path
from urllib.parse import urlencode, urlsplit


def load_settings(env_file: Path | None) -> dict[str, str]:
    values = {}
    if env_file:
        for line in env_file.read_text(encoding="utf-8-sig").splitlines():
            if not line.strip() or line.lstrip().startswith("#") or "=" not in line:
                continue
            name, value = line.split("=", 1)
            values[name.strip().removeprefix("export ")] = value.strip().strip("'\"")
    return {**values, **os.environ}


def request(url: str, method: str = "GET", *, connect_host: str = "", headers=None, body=None):
    endpoint = urlsplit(url)
    if endpoint.scheme not in ("http", "https") or not endpoint.hostname or endpoint.username or endpoint.password:
        raise ValueError("Invalid endpoint")
    connection_class = http.client.HTTPSConnection if endpoint.scheme == "https" else http.client.HTTPConnection
    port = endpoint.port or (443 if endpoint.scheme == "https" else 80)
    connection = connection_class(connect_host or endpoint.hostname, port, timeout=10)
    path = endpoint.path or "/"
    if endpoint.query:
        path += "?" + endpoint.query
    try:
        connection.request(method, path, body=body, headers={"Host": endpoint.netloc, **(headers or {})})
        response = connection.getresponse()
        status = response.status
        try:
            payload = json.loads(response.read(1048576))
        except (ValueError, UnicodeError):
            payload = {}
        return status, payload if isinstance(payload, dict) else {}
    finally:
        connection.close()


def request_token(settings: dict[str, str]) -> tuple[int, str | None]:
    basic = base64.b64encode(
        (settings["AGENTID_CLIENT_ID"] + ":" + settings["AGENTID_CLIENT_SECRET"]).encode()
    ).decode("ascii")
    status, payload = request(
        settings["AGENTID_TOKEN_URL"], "POST", connect_host=settings.get("CONNECT_HOST", ""),
        headers={"Authorization": "Basic " + basic, "Content-Type": "application/x-www-form-urlencoded"},
        body=urlencode({"grant_type": "client_credentials"}),
    )
    token = payload.get("access_token")
    return status, token if status == 200 and isinstance(token, str) and token else None


def check_identity(url: str, label: str, expected_status: int, expected_code: str, token: str | None = None) -> bool:
    headers = {"Authorization": "Bearer " + token} if token else {}
    try:
        status, payload = request(url, headers=headers)
    except (OSError, ValueError, http.client.HTTPException):
        print(f"{label}: no HTTP status request_failed")
        return False
    match = status == expected_status and (
        payload.get("auth") == "agentid" and payload.get("caller") == "shopping-agent"
        and payload.get("mode") == "required" if expected_status == 200
        else payload.get("code") == expected_code
    )
    print(f"{label}: {status} {expected_code if match else 'unexpected_response'}")
    return match


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Demonstrate required-mode AgentID authentication.")
    parser.add_argument("--env-file", type=Path)
    args = parser.parse_args(argv)
    try:
        settings = load_settings(args.env_file)
    except (OSError, UnicodeError):
        print("Configuration: env_file_unavailable")
        return 1
    url = settings.get("AGENTPAY_URL", "http://localhost:8090").rstrip("/") + "/api/shopping/agent-identity"
    missing = check_identity(url, "No credentials", 403, "agent_identity_required")
    forged = check_identity(url, "Forged token", 403, "agent_identity_invalid", "fake-agentid-token")
    try:
        status, token = request_token(settings)
    except (KeyError, OSError, ValueError, http.client.HTTPException):
        print("Real token: no HTTP status token_request_failed")
        return 1
    if not token:
        print(f"Real token: {status} token_request_failed")
        return 1
    valid = check_identity(url, "Real token", 200, "auth=agentid", token)
    return 0 if missing and forged and valid else 1


if __name__ == "__main__":
    raise SystemExit(main())
