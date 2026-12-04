from django.urls import path

from .views import UserRegistrationView, UserLoginView, UserProfileView, ChangePasswordView, SellerDashboardView, CustomerDashboardView

from rest_framework_simplejwt.views import TokenRefreshView, TokenBlacklistView


urlpatterns = [
    path('register/', UserRegistrationView.as_view(), name='user-register'),
    path('login/', UserLoginView.as_view(), name='user-login'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
    path('profile/', UserProfileView.as_view(), name='user-profile'),
    path('change-password/', ChangePasswordView.as_view(), name='change-password'),
    path('logout/', TokenBlacklistView.as_view(), name='logout'),
    path('seller-dashboard/', SellerDashboardView.as_view(), name='seller-dashboard'),
    path('customer-dashboard/', CustomerDashboardView.as_view(), name='customer-dashboard'),
]