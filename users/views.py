from typing import Optional
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.common.exceptions import DomainError
from apps.common.http import domain_error_to_response
from .dependencies import get_user_service
from .interfaces import IUserService
from .serializers import (
    AddCreditsSerializer,
    UserCreateSerializer,
    UserResponseSerializer,
    UserUpdateSerializer,
)


class BaseUserAPIView(APIView):
    """
    Base view supporting constructor dependency injection for IUserService.
    All user endpoints require a valid JWT access token (IsAuthenticated).
    """
    # Every user-management endpoint requires a valid JWT access token.
    # Clients must send: Authorization: Bearer <access-token>
    permission_classes = [IsAuthenticated]

    user_service: Optional[IUserService] = None

    def __init__(self, user_service: Optional[IUserService] = None, **kwargs):
        super().__init__(**kwargs)
        self._user_service = user_service

    def get_service(self) -> IUserService:
        return self._user_service or self.user_service or get_user_service()


class UserListCreateAPIView(BaseUserAPIView):
    """List all users or create a new user."""

    def get(self, request: Request) -> Response:
        users = self.get_service().list_users()
        serializer = UserResponseSerializer(users, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request: Request) -> Response:
        serializer = UserCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            user = self.get_service().create_user(serializer.to_dto())
        except DomainError as exc:
            return domain_error_to_response(exc)
        return Response(UserResponseSerializer(user).data, status=status.HTTP_201_CREATED)


class UserDetailAPIView(BaseUserAPIView):
    """Retrieve, update, or delete a specific user."""

    def get(self, request: Request, user_id: int) -> Response:
        try:
            user = self.get_service().get_user(user_id)
        except DomainError as exc:
            return domain_error_to_response(exc)
        return Response(UserResponseSerializer(user).data, status=status.HTTP_200_OK)

    def patch(self, request: Request, user_id: int) -> Response:
        serializer = UserUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        try:
            user = self.get_service().update_user(user_id, serializer.to_dto())
        except DomainError as exc:
            return domain_error_to_response(exc)
        return Response(UserResponseSerializer(user).data, status=status.HTTP_200_OK)

    def delete(self, request: Request, user_id: int) -> Response:
        try:
            self.get_service().delete_user(user_id)
        except DomainError as exc:
            return domain_error_to_response(exc)
        return Response(status=status.HTTP_204_NO_CONTENT)


class UserAddCreditsAPIView(BaseUserAPIView):
    """Add credits to a user's account."""

    def post(self, request: Request, user_id: int) -> Response:
        serializer = AddCreditsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            user = self.get_service().add_credits(
                user_id=user_id,
                amount=serializer.validated_data["amount"],
            )
        except DomainError as exc:
            return domain_error_to_response(exc)
        return Response(UserResponseSerializer(user).data, status=status.HTTP_200_OK)
