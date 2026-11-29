class DomainError(Exception):
    """Base exception for business/domain layer errors."""

    def __init__(self, message: str, code: str = "domain_error"):
        self.message = message
        self.code = code
        super().__init__(message)


class NotFoundError(DomainError):
    """Raised when a requested entity does not exist."""

    def __init__(self, message: str = "Resource not found."):
        super().__init__(message=message, code="not_found")


class ValidationError(DomainError):
    """Raised when domain validation or state transition rules fail."""

    def __init__(self, message: str = "Invalid input."):
        super().__init__(message=message, code="validation_error")


class ConflictError(DomainError):
    """Raised when an operation conflicts with existing state (e.g. duplicate unique field)."""

    def __init__(self, message: str = "Resource conflict."):
        super().__init__(message=message, code="conflict")
