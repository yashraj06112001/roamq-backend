from rest_framework import status
from rest_framework.response import Response
from .exceptions import ConflictError, DomainError, NotFoundError, ValidationError


def domain_error_to_response(exc: DomainError) -> Response:
    """Map domain exceptions to consistent HTTP responses."""
    if isinstance(exc, NotFoundError):
        return Response(
            {"detail": exc.message, "code": exc.code},
            status=status.HTTP_404_NOT_FOUND,
        )
    if isinstance(exc, ConflictError):
        return Response(
            {"detail": exc.message, "code": exc.code},
            status=status.HTTP_409_CONFLICT,
        )
    if isinstance(exc, ValidationError):
        return Response(
            {"detail": exc.message, "code": exc.code},
            status=status.HTTP_400_BAD_REQUEST,
        )
    return Response(
        {"detail": exc.message, "code": exc.code},
        status=status.HTTP_400_BAD_REQUEST,
    )
