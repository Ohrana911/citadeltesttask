from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    ActivateKeyView,
    ChangePasswordView,
    LoginView,
    ProfileView,
    RefreshActivationKeyView,
    RegisterView,
)

urlpatterns = [
    path('register/', RegisterView.as_view(), name='api-register'),
    path('login/', LoginView.as_view(), name='api-login'),
    path('token/refresh/', TokenRefreshView.as_view(), name='api-token-refresh'),
    path('profile/', ProfileView.as_view(), name='api-profile'),
    path('profile/refresh-key/', RefreshActivationKeyView.as_view(), name='api-profile-refresh-key'),
    path('profile/change-password/', ChangePasswordView.as_view(), name='api-profile-change-password'),
    path('activate-key/', ActivateKeyView.as_view(), name='api-activate-key'),
]