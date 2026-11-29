from django.urls import path
from .views import UserAddCreditsAPIView, UserDetailAPIView, UserListCreateAPIView

app_name = "users"

urlpatterns = [
    path("", UserListCreateAPIView.as_view(), name="user-list-create"),
    path("<int:user_id>/", UserDetailAPIView.as_view(), name="user-detail"),
    path("<int:user_id>/credits/", UserAddCreditsAPIView.as_view(), name="user-add-credits"),
]
