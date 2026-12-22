"""Read the required secrets from the environment."""

import os


def required_secret(name: str) -> str:
    """Return the named secret, or raise RuntimeError when it is missing or blank."""
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"{name} is not set. Generate Sanduni/.env with scripts/generate-env.py.")
    return value
