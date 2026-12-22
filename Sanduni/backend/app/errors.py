"""Define the base error shared by the component services."""


class ServiceError(Exception):
    """Carry a rejected rule's response status, stable code, and public message."""

    def __init__(self, status_code: int, code: str, detail: str) -> None:
        """Store the status, code, and public detail for the caller."""
        super().__init__(detail)
        self.status_code = status_code
        self.code = code
        self.detail = detail
