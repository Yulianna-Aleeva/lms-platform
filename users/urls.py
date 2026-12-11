from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from users.views import (
    PaymentCreateAPIView,
    PaymentListAPIView,
    PaymentStatusAPIView,
    UserCreateAPIView,
    UserListAPIView,
    UserRetrieveUpdateDestroyAPIView,
)

app_name = 'users'

# === МАРШРУТЫ ПРИЛОЖЕНИЯ USERS ===
urlpatterns = [
    # авторизация и регистрация
    path('users/register/', UserCreateAPIView.as_view(), name='user_register'),
    path('users/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('users/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    # CRUD профилей пользователей
    path('users/', UserListAPIView.as_view(), name='user_list'),
    path('users/<int:pk>/', UserRetrieveUpdateDestroyAPIView.as_view(), name='user_profile'),
    # платежи и интеграция со Stripe
    path('payments/', PaymentListAPIView.as_view(), name='payment_list'),
    path('payments/create/', PaymentCreateAPIView.as_view(), name='payment_create'),
    path('payments/<int:pk>/status/', PaymentStatusAPIView.as_view(), name='payment_status'),
]
