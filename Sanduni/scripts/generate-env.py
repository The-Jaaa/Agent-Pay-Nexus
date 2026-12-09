import os
import secrets
from pathlib import Path


SECRET_NAMES = (
    "POSTGRES_PASSWORD",
    "ADMIN_TOKEN",
    "MERCHANT_SIGNING_SECRET",
    "TRUSTED_SURFACE_SIGNING_SECRET",
    "SHOPPING_SERVICE_TOKEN",
    "MERCHANT_SERVICE_TOKEN",
    "WALLET_SERVICE_TOKEN",
    "BANK_SERVICE_TOKEN",
    "AUDIT_SERVICE_TOKEN",
)


def main() -> None:
    project = Path(__file__).resolve().parents[1]
    values = {name: secrets.token_urlsafe(32) for name in SECRET_NAMES}
    lines = (project / ".env.example").read_text(encoding="utf-8").splitlines()
    try:
        descriptor = os.open(project / ".env", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        raise SystemExit(".env already exists. Keep it or move it before generating a new one.") from None

    with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as output:
        for line in lines:
            name, _, _ = line.partition("=")
            output.write(f"{name}={values[name]}\n" if name in values else f"{line}\n")
    print("Created Sanduni/.env.")


if __name__ == "__main__":
    main()
