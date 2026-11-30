from typing import Optional
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.common.exceptions import DomainError
from apps.common.http import domain_error_to_response
from .dependencies import get_package_service
from .interfaces import IPackageService
from .serializers import (
    PackageCreateSerializer,
    PackageResponseSerializer,
    PackageStatusUpdateSerializer,
    PackageUpdateSerializer,
)


class BasePackageAPIView(APIView):
    """
    Base view supporting constructor dependency injection for IPackageService.
    All package endpoints require a valid JWT access token.
    """
    permission_classes = [IsAuthenticated]

    package_service: Optional[IPackageService] = None

    def __init__(self, package_service: Optional[IPackageService] = None, **kwargs):
        super().__init__(**kwargs)
        self._package_service = package_service

    def get_service(self) -> IPackageService:
        """Return injected service instance or fall back to the DI container."""
        return self._package_service or self.package_service or get_package_service()


class PackageListCreateAPIView(BasePackageAPIView):
    """List packages (with optional status/state/location filters) or create a new package."""

    def get(self, request: Request) -> Response:
        status_filter = request.query_params.get("status")
        state = request.query_params.get("state")
        location = request.query_params.get("location")

        try:
            packages = self.get_service().list_packages(
                status_filter=status_filter,
                state=state,
                location=location,
            )
        except DomainError as exc:
            return domain_error_to_response(exc)

        serializer = PackageResponseSerializer(packages, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request: Request) -> Response:
        serializer = PackageCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            package = self.get_service().create_package(serializer.to_dto())
        except DomainError as exc:
            return domain_error_to_response(exc)
        return Response(
            PackageResponseSerializer(package).data,
            status=status.HTTP_201_CREATED,
        )


class PackageDetailAPIView(BasePackageAPIView):
    """Retrieve, partially update, or delete a specific package by package_id."""

    def get(self, request: Request, package_id: str) -> Response:
        try:
            package = self.get_service().get_package(package_id)
        except DomainError as exc:
            return domain_error_to_response(exc)
        return Response(
            PackageResponseSerializer(package).data,
            status=status.HTTP_200_OK,
        )

    def patch(self, request: Request, package_id: str) -> Response:
        serializer = PackageUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        try:
            package = self.get_service().update_package(package_id, serializer.to_dto())
        except DomainError as exc:
            return domain_error_to_response(exc)
        return Response(
            PackageResponseSerializer(package).data,
            status=status.HTTP_200_OK,
        )

    def delete(self, request: Request, package_id: str) -> Response:
        try:
            self.get_service().delete_package(package_id)
        except DomainError as exc:
            return domain_error_to_response(exc)
        return Response(status=status.HTTP_204_NO_CONTENT)


class PackageStatusUpdateAPIView(BasePackageAPIView):
    """Update a package's lifecycle status."""

    def patch(self, request: Request, package_id: str) -> Response:
        serializer = PackageStatusUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            package = self.get_service().update_package_status(
                package_id=package_id,
                new_status=serializer.validated_data["status"],
            )
        except DomainError as exc:
            return domain_error_to_response(exc)
        return Response(
            PackageResponseSerializer(package).data,
            status=status.HTTP_200_OK,
        )
