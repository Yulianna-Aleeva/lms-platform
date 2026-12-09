from django.urls import path

from users.views import PaymentListAPIView, UserRetrieveUpdateAPIView

app_name = 'users'

# === МАРШРУТЫ ПРИЛОЖЕНИЯ USERS ===
urlpatterns = [
    path('users/<int:pk>/', UserRetrieveUpdateAPIView.as_view(), name='user_profile'),
    path('payments/', PaymentListAPIView.as_view(), name='payment_list'),
]
