from django.urls import path

from users.views import UserRetrieveUpdateAPIView

app_name = 'users'

# === МАРШРУТЫ ПРИЛОЖЕНИЯ USERS ===
urlpatterns = [
    path('users/<int:pk>/', UserRetrieveUpdateAPIView.as_view(), name='user_profile'),
]
