from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import (
    RegisterView,
    MeView,
    UserView,
    FollowedUserView,
    FollowUserView,
    UserFollowersListView,
    UserFollowingListView,
    BlockUserView,
    BlockedUsersListView,
    UserInterestView,
    UserDetailView,
    ChangePasswordView,
    DeleteAccountView,
    AdminTokenObtainPairView,
)

urlpatterns = [
    path("auth/register/", RegisterView.as_view(), name="register"),
    path("auth/login/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("auth/admin-login/", AdminTokenObtainPairView.as_view(), name="admin_token_obtain_pair"),
    path("auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("users/me/", MeView.as_view(), name="user-me"),
    path("users/<int:pk>/", UserView.as_view(), name="user-user"),
    path("users/<int:pk>/followed/", FollowedUserView.as_view(), name="user-followed"),
    path("users/<int:pk>/follow/", FollowUserView.as_view(), name="user-follow"),
    path("users/<int:pk>/followers/", UserFollowersListView.as_view(), name="user-followers"),
    path("users/<int:pk>/following/", UserFollowingListView.as_view(), name="user-following"),
    path("users/blocked/", BlockedUsersListView.as_view(), name="blocked-users"),
    path("users/<int:pk>/block/", BlockUserView.as_view(), name="user-block"),
    path("auth/password/change/", ChangePasswordView.as_view(), name="change-password"),
    path("users/me/delete/", DeleteAccountView.as_view(), name="delete-account"),
    path("users/<int:pk>/", UserDetailView.as_view(), name="user-detail"),
    path("users/me/interests/", UserInterestView.as_view(), name="user-interests"),
]
