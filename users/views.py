from rest_framework import generics

from users.models import User
from users.serializers import UserSerializer


# === КОНТРОЛЛЕР ПРОФИЛЯ ПОЛЬЗОВАТЕЛЯ ===
class UserRetrieveUpdateAPIView(generics.RetrieveUpdateAPIView):
    """Просмотр (GET) и редактирование (PUT/PATCH) профиля пользователя.
    Использован RetrieveUpdateAPIView (расширение UpdateAPIView), чтобы удобно видеть текущие данные перед правкой."""

    # выборка всех пользователей для поиска нужного профиля по pk
    # TODO: закрыть доступ через permissions.py (разрешить правку только владельцу профиля)
    queryset = User.objects.all()
    # сериализатор с безопасным набором полей профиля
    serializer_class = UserSerializer
