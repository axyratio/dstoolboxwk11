from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from users.views import register, login, profile

urlpatterns = [
    path("register/",      register,                       name="user-register"),
    path("login/",         login,                          name="user-login"),
    path("profile/",       profile,                        name="user-profile"),
    path("token/refresh/", TokenRefreshView.as_view(),     name="token-refresh"),
]
